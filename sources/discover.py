#!/usr/bin/env python3
"""Return minimal Codex thread and picker metadata over a short-lived stdio pipe."""
from __future__ import annotations

import asyncio
import json
import os
import re
from pathlib import Path

PAGE_LIMIT = 16
TIMEOUT = 6.0
LABEL = re.compile(r"[\w./+ :()@-]{1,120}")
CALLS = {"initialize", "initialized", "thread/read", "model/list"}


def label(value):
    if isinstance(value, str) and LABEL.fullmatch(value) and value.strip():
        return value.strip()
    return None


def empty():
    return {"current": None, "coverage": "unknown", "models": []}


async def inspect(call, thread_id):
    """Never use another thread, stored defaults or the wrong provider as evidence."""
    out = empty()
    try:
        await call("initialize", {"clientInfo": {"name": "model_fit", "title": "Model Fit", "version": "1"}})
        await call("initialized", {})
        result = await call("thread/read", {"threadId": thread_id, "includeTurns": False})
        thread = result.get("thread")
        if not isinstance(thread, dict) or thread.get("id") != thread_id:
            return out
        current = label(thread.get("model"))
        if current:
            out["current"] = {"model": current, "effort": label(thread.get("reasoningEffort"))}
        provider = label(thread.get("modelProvider"))
        if not provider:
            return out
        params = {"modelProvider": provider, "includeHidden": False, "limit": 50}
        seen = set()
        models = {}
        incomplete = False
        for _ in range(PAGE_LIMIT):
            page = await call("model/list", dict(params))
            data = page.get("data")
            if not isinstance(data, list):
                break
            out["coverage"] = "partial"
            for item in data:
                if not isinstance(item, dict):
                    incomplete = True
                    continue
                if item.get("hidden", False) is not False:
                    continue
                name = label(item.get("model")) or label(item.get("id"))
                if not name:
                    incomplete = True
                    continue
                if name not in models:
                    row = {"model": name, "efforts": []}
                    models[name] = row
                    out["models"].append(row)
                efforts = item.get("supportedReasoningEfforts")
                if not isinstance(efforts, list) or not efforts:
                    incomplete = True
                    continue
                for opt in efforts:
                    value = label(opt.get("reasoningEffort")) if isinstance(opt, dict) else None
                    if not value:
                        incomplete = True
                    elif value not in models[name]["efforts"]:
                        models[name]["efforts"].append(value)
            cursor = page.get("nextCursor")
            if cursor is None:
                if "nextCursor" in page and not incomplete:
                    out["coverage"] = "complete"
                break
            if not isinstance(cursor, str) or not cursor or cursor in seen:
                break
            seen.add(cursor)
            params["cursor"] = cursor
    except (OSError, RuntimeError, ValueError, asyncio.TimeoutError, asyncio.IncompleteReadError):
        pass
    return out


async def run(executable, thread_id):
    proc = await asyncio.create_subprocess_exec(
        executable, "app-server", "--stdio", stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL,
        limit=2 * 1024 * 1024)
    loop = asyncio.get_running_loop()
    deadline = loop.time() + TIMEOUT
    request_id = 0

    async def exchange(method, params):
        nonlocal request_id
        if method not in CALLS:
            raise ValueError("Unsupported request")
        message = {"method": method, "params": params}
        if method != "initialized":
            request_id += 1
            message["id"] = request_id
        proc.stdin.write((json.dumps(message) + "\n").encode())
        await proc.stdin.drain()
        if "id" not in message:
            return {}
        while True:
            line = await proc.stdout.readline()
            if not line:
                raise RuntimeError("Closed pipe")
            response = json.loads(line)
            if not isinstance(response, dict):
                raise ValueError("Unexpected response")
            if "method" in response:
                if "id" in response:
                    raise RuntimeError("Client interaction required")
                continue
            if response.get("id") != request_id:
                continue
            if "error" in response or not isinstance(response.get("result"), dict):
                raise RuntimeError("No result")
            return response["result"]

    async def call(method, params):
        return await asyncio.wait_for(exchange(method, params), timeout=deadline - loop.time())

    try:
        return await inspect(call, thread_id)
    finally:
        proc.stdin.close()
        try:
            await asyncio.wait_for(proc.wait(), timeout=0.6)
        except asyncio.TimeoutError:
            if proc.returncode is None:
                try:
                    proc.kill()
                except ProcessLookupError:
                    pass
            await proc.communicate()


def discover(env):
    cli = Path(env.get("CODEX_APP_RUNTIME_CLI_PATH", ""))
    thread_id = env.get("CODEX_THREAD_ID", "")
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", thread_id):
        return empty()
    if not cli.is_absolute() or cli.name.lower() not in {"codex", "codex.exe"}:
        return empty()
    if not cli.is_file() or not os.access(cli, os.X_OK):
        return empty()
    return asyncio.run(run(str(cli), thread_id))


if __name__ == "__main__":
    try:
        print(json.dumps(discover(os.environ), ensure_ascii=True))
    except (OSError, RuntimeError, ValueError, asyncio.TimeoutError):
        print(json.dumps(empty()))
