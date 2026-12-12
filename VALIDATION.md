# Validation

**v0.3.0-preview** · 12 December 2026

## Offline checks

The build and package checks passed on macOS with Python 3.9.6 and 3.12.16. All 52 offline tests passed on each version.

```sh
python3 tools/build.py --check
python3 tools/check.py
python3 -m unittest discover -s tests -p 'test_*.py'
```

The checks cover generated files, metadata, links, discovery responses, installation and recovery. The Codex skill validator accepted the entry. An upgrade from the four previous entries preserved all 16 original files in a separate backup.

## Desktop observations

One Codex desktop session returned the active setting and the available model list. In one trial, the user switched models after the recommendation and the task continued after a separate start message. The recommendation wording was refined after that trial.

The 76 conversation scenarios are specifications. A full behavior run, consistent handoffs across clients, recommendation quality and usage savings remain unverified.

[Testing guide](docs/TESTING.md) · [GitHub Actions](https://github.com/yuezjo/model-fit/actions)
