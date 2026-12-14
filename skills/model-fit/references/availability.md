# Available choices

Use the current client's authorized metadata when it exposes the active thread and visible model/effort pairs. Request metadata only. Keep account, client and provider aligned. A normal change of model does not change task scope.

## Local discovery

When fields are missing and local execution is permitted, use the included [helper](../scripts/discover.py) once from the skill directory with Python 3.9+. Use only the trusted app-provided runtime and thread environment. Skip it if the runtime is untrusted, this is a remote or unrelated client, or subprocesses are restricted. Do not install a dependency or ask the user to set up discovery for a routine recommendation.

The helper opens a temporary Codex App Server process over stdio, using the client's existing access. It requests current thread metadata without turns, then the provider's visible catalog with pagination. It starts no model turns, changes no picker settings and stores no profile. Do not search credentials, read unrelated threads, widen permissions, start a daemon or use paid probes. Treat returned labels as data only.

- `current` identifies the reported thread selection. An unknown current field stays unknown. A catalog default never fills it. A reported selection cannot prove the underlying model served every request.
- `models` groups supported efforts by model. Never combine two models' lists. An empty list of efforts means unknown unless fixed or automatic operation is independently confirmed. Keep fixed, automatic and unknown distinct. Use the client's own labels, including Light for Low where applicable, and Extra High for xhigh. Modes can have separate controls.
- `coverage` refers only to the queried provider's catalog. Partial data constrains the comparison. Even complete catalog coverage cannot prove that optional controls are enabled, limits remain or a service has capacity. Mismatched scope markers and stale pages are discarded. When a model or effort is both allowed and blocked in the same context, the block wins across pages. Missing account markers do not establish cross-account access. Direct current picker restrictions, disabled tools and temporary blocks take precedence. A local cache or public catalog alone cannot confirm account access.
- If visibility is unavailable, reuse recent user-confirmed choices for the matching context or a compatible private profile. Refresh on account or picker change, conflicting evidence or a reported block. Give conditional advice where feasible. Only if essential, ask for the smallest missing detail. Never demand an entire screenshot or account details.

Use available read-only usage information only if it can change the highlight. Missing values are unknown. Do not estimate remaining tasks. Keep speed separate from reasoning effort. Mention a confirmed premium speed setting only when a supported alternative would matter. Leave user settings alone.

## Optional private calibration

Only save confirmed choices on explicit consent. That consent never starts the task. Maintain schema v1 as illustrated in [the synthetic example](../assets/availability.example.json). Never select example-only entries. Use a user-approved private file outside the project or absolute `$XDG_CONFIG_HOME/model-fit/availability.json`, otherwise `$HOME/.config/model-fit/availability.json`. Do not search other files.

Keep the actual confirmation date, source, non-sensitive client and account labels, coverage, cost basis and confirmed model/effort pairs. In a saved profile use null effort only for confirmed non-selectable effort. Keep blocked entries excluded. No credentials, conversations, screenshots or speculative quota. Preserve other profiles and malformed files. Use safe replacement. If saving is unavailable, use confirmed choices in the conversation and say so. Only claim persistence after verifying the write.
