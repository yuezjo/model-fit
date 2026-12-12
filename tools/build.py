#!/usr/bin/env python3
"""Build the self-contained Model Fit skill from one maintained rule set.

Python 3.9+; standard library only. Does not install skills or touch user settings.
"""
from __future__ import annotations

import argparse
import posixpath
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "model-fit"
FILES = {
    "SKILL.md": "skill.template.md",
    "agents/openai.yaml": "openai.yaml",
    "references/availability.md": "availability.md",
    "references/model-selection.md": "model-selection.md",
    "references/recovery.md": "recovery.md",
    "assets/availability.example.json": "availability.example.json",
    "scripts/discover.py": "discover.py",
}


def render_outputs() -> dict[Path, str]:
    outputs = {}
    destinations = {source: dest for dest, source in FILES.items()}
    for dest, source in FILES.items():
        text = (ROOT / "sources" / source).read_text(encoding="utf-8")
        if source.endswith(".md"):
            # Maintained files are siblings. Resolve links again for the installed layout.
            for origin, target in destinations.items():
                path = posixpath.relpath(target, posixpath.dirname(dest) or ".")
                text = text.replace(f"]({origin})", f"]({path})")
        if re.search(r"\{\{[A-Z_]+\}\}", text):
            raise ValueError(f"Unresolved template marker in {source}")
        outputs[Path("skills") / NAME / dest] = text
    return outputs


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Report stale/missing generated files without writing")
    args = parser.parse_args()
    outputs = render_outputs()
    stale = []
    for relative, expected in outputs.items():
        destination = ROOT / relative
        if args.check:
            if not destination.is_file() or destination.read_text(encoding="utf-8") != expected:
                stale.append(str(relative))
        else:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(expected, encoding="utf-8")
    if stale:
        print("Generated files differ; run python3 tools/build.py:")
        print("\n".join(stale))
        return 1
    print(f"{'Verified' if args.check else 'Built'} {len(outputs)} files for ${NAME}.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError) as exc:
        raise SystemExit(f"Build failed: {exc}") from exc
