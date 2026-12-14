# Validation

**v0.3.1-preview** · 14 December 2026

## Offline checks

The build, package and skill metadata checks passed on macOS 27.3 (Apple silicon). Python 3.9.6 and 3.12.16 each passed the same 102 tests. Coverage includes model availability, recommendation examples, installation, backup and recovery. The 114 conversation scenarios in `tests/scenarios.json` were checked for structure only.

```sh
python3 tools/build.py --check
python3 tools/check.py
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

## Text trials

The seven skill files match those tested in 12 synthetic tasks using the Codex CLI bundled with the desktop app. The test supplied five available settings, used GPT-6.2 Sol Medium for advice and followed the Balanced pick with a separate start in the same conversation. The tasks included writing, reports, reconciliation, file inventories and SQL. Tools were disabled during generation.

All 12 first responses to the start message passed the predefined task checks. Six of nine English requests received some Chinese text in the recommendation. The final English deliverables remained in English.

In this sample, execution alone used fewer estimated credits in total than direct execution on Sol Medium. Including advice reversed that result. Cache reuse differed across runs, and most of the execution savings came from three flexible writing tasks. These estimates do not establish savings on a user's plan.

The sample was small and included similar tasks. It did not test the desktop interface, attachment transfer, live store operations or editorial quality. A separate start is an instruction to the model. A client may still return an early answer.

[Testing guide](docs/TESTING.md) · [GitHub Actions](https://github.com/yuezjo/model-fit/actions) · [Previous release checks](https://github.com/yuezjo/model-fit/blob/v0.3.0-preview/VALIDATION.md)
