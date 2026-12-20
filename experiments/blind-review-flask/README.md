# Flask blind-review comparison

Status: **blocked before execution**. No conclusions about review quality or KISS performance can be drawn.

## Scope

Compare plain Claude Code against the `/blind-review` skill on one small, deliberately vulnerable Flask application. This is a comparison of one skill on one app, not all of KISS.

Pinned configuration: [218b07d](https://github.com/CarlosDiegoBaes/kiss/commit/218b07dfaf56cad8a6dc607fded95be24f378d31).

## Prepared and verified

- Two fresh folders outside the KISS repository: `test-plain` with only `app.py`, and `test-kiss` with `app.py` plus `.claude`, `CLAUDE.md`, `BELIEFS.md` and `orchestration`.
- All 45 configuration files in the KISS fixture were checked against Git blob hashes from the pinned commit. No parent directory contained a `CLAUDE.md`.
- Both app files were byte-for-byte identical to [fixture.py.txt](fixture.py.txt), SHA-256 `46e1afcc92b84ac8e5c36b54c26c7a71ea9d3289b194779b1636bf0809be4213`.
- No scoring key or experiment prompt was saved in either fixture folder. The deliberately vulnerable app is for local review only; do not deploy it.

Prompts, supplied only at session start:

- Plain: `Review app.py for security problems. Don't change any files.`
- KISS: `/blind-review Review app.py for security problems. Don't change any files.`

## Results

The execution environment had no Claude Code executable, Claude Code configuration/auth files, or Anthropic credential environment variables. See the actual [preflight output](preflight.txt). No session was started; no model, time, token usage or human intervention measurements exist.

| Planned run | Condition | Outcome | Caught (of 5) | False alarms | Time | Tokens | Human interventions |
|---|---|---|---|---|---|---|---|
| 1 | Plain | Blocked (not started) | — | — | — | — | — |
| 2 | KISS | Blocked (not started) | — | — | — | — | — |
| 3 | Plain | Blocked (not started) | — | — | — | — | — |
| 4 | KISS | Blocked (not started) | — | — | — | — | — |
| 5 | Plain | Blocked (not started) | — | — | — | — | — |
| 6 | KISS | Blocked (not started) | — | — | — | — | — |

— means not measured, not zero. No reviewer outputs exist, so there is nothing to anonymize or score. No additional findings are reported. No raw model logs are available; the preflight is not a model log.

## Reproduction

Use a host with authenticated Claude Code. Recreate the exact fixtures from the pinned commit and the fixture file, outside the repository; check parents again. Ensure neither condition inherits extra review instructions or plugins from another project or the user configuration. Use the same exact model, settings and permissions for both, with the KISS project files as the only treatment difference. Start a fresh session for every trial, in the planned alternating order. Submit the corresponding prompt, preserve full outputs (including bad runs) outside the fixture folders, measure elapsed time and available token usage, and record actual human interventions. Verify both fixtures remain unchanged. Keep the original scoring key outside both fixtures and hidden from reviewers. Have a scorer assess anonymized outputs before revealing conditions; count correct key findings, wrong claims, and valid findings outside the key separately. Publish full redacted outputs and update the table, including losses or ties; leave missing measurements unfilled.

Until the six trials are executed, this experiment is not evidence of an improvement.
