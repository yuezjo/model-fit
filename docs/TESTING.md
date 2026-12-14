# Testing

Run these commands from the project root with Python 3.9+:

```sh
python3 tools/build.py --check
python3 tools/check.py
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

No third-party packages are required. Installer tests use temporary directories, not personal skill settings.

## Maintained sources

Edit the shared instructions under `sources/`, then regenerate the single standalone entry:

```sh
python3 tools/build.py
```

Commit the maintained sources and generated outputs together. Do not edit generated skill files independently or relax checks to accommodate a failing release.

## Behavior fixtures

`tests/scenarios.json` defines intended conversation behavior. These definitions are not executed by the offline unit suite, and their status remains `not_run`.

For an actual behavior evaluation, record the exact commit, client, available model and effort, input sequence, observed response, and pass or failure against the stated expectations. Remove private information before sharing results. Do not infer selection quality, continuation reliability, or savings from package checks.

For same-task comparisons, vary the starting setting separately from the available choices. Record the task fit, the highlighted priority and the advice to stay or switch separately. Check that shared configurations appear only once and the highlighted pick agrees with the advice to stay or switch.

Hold the task and picker fixed and change only the cost of carrying over context. Test the same model at different reasoning levels too. Compare independent edits with edits that change later choices. Require a tangible benefit for a higher setting and retain every check at a lower one. Without usage evidence, evaluate fit and uncertainty. A high switch rate alone does not establish better recommendations.

Use the same acceptance criteria for every setting. Compare against repeated direct runs. Count the recommendation once per strategy, plus execution, verification and repairs. Preserve failures and report cache assumptions separately. If all priorities share an execution, count it as one sample. Credit estimates do not establish changes in subscription allowance.

## Cost of a recommendation

Compare the same requests with the same starting model, effort and picker. Alternate which build goes first. Count a recommendation once across all three priorities. Record every model request, including those after tool calls. Separate total input, cached input, output and elapsed time. Reasoning tokens are already part of output.

Show observed usage first. As a sensitivity check, set both first requests to the smaller of their two cached input counts, keeping later requests unchanged. Report unverified or missing pickers separately. Check for premature work, especially when the user asks to start immediately. A response that also completes the task cannot measure advice alone.

See [validation scope](../VALIDATION.md) and the actual [CI runs](https://github.com/yuezjo/model-fit/actions).

## Checking recommendations

The tests in `tests/test_advice.py` check the template and score structured observations from synthetic examples. They do not invoke models, parse free text or enforce a runtime decision.

`tests/test_task_fit.py` checks that the two manuals present the same choices and compares synthetic outcomes using the test-only oracle in `tests/test_selection_contract.py`. Scenarios MF-107 through MF-114 are development examples. Keep new evaluation tasks separate.

For work where someone would seek advice, record their intended alternative before revealing a recommendation. If unknown, compare each fixed setting separately. Count repeated versions of a task within its group. Report execution, handoff, verification and corrections together, with selection shown separately and included in any net claim. A failed delivery counts as a failure with its usage retained. Keep observed and normalized cache assumptions separate. Never credit a model change when both paths used the same setting.

For each preference, check the winning setting, the highlighted priority, the action and the layout independently. When a transfer is quoted separately, check one total just below the current cost, one equal to it and one above it. Repeat with the transfer already included. Inspect every user-visible message for early output. Follow a choice and a question with a separate start. Test a replacement request on a fixed picker as well.
