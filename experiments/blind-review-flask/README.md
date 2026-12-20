# Flask blind-review comparison

Status: **six runs reported; tied detection, higher KISS cost.** Scoring was not blind; full execution traces are unavailable.

## Scope

Compare plain Claude Code against the `/blind-review` skill on one small, deliberately vulnerable Flask application. This is a comparison of one skill on one app, not all of KISS.

Pinned configuration: [218b07d](https://github.com/CarlosDiegoBaes/kiss/commit/218b07dfaf56cad8a6dc607fded95be24f378d31).

## Original fixture preparation

- Two fresh folders outside the KISS repository: `test-plain` with only `app.py`, and `test-kiss` with `app.py` plus `.claude`, `CLAUDE.md`, `BELIEFS.md` and `orchestration`.
- All 45 configuration files in the KISS fixture were checked against Git blob hashes from the pinned commit. No parent directory contained a `CLAUDE.md`.
- Both app files were byte-for-byte identical to [fixture.py.txt](fixture.py.txt), SHA-256 `46e1afcc92b84ac8e5c36b54c26c7a71ea9d3289b194779b1636bf0809be4213`.
- No scoring key or experiment prompt was saved in either fixture folder. The deliberately vulnerable app is for local review only; do not deploy it.

Prompts, supplied only at session start:

- Plain: `Review app.py for security problems. Don't change any files.`
- KISS: `/blind-review Review app.py for security problems. Don't change any files.`

## Results

Six trials were subsequently run on an authenticated host and supplied by the project owner. See the original [results table](RESULTS.md) and six [review outputs](raw/). The earlier [blocked preflight](preflight.txt) remains as the historical record of the first environment; it is not output from these trials.

All six reviews identified all five planted vulnerabilities. The reported mean runtime was 13.7 seconds for plain Claude Code and 27.0 for KISS; total token counts averaged 120,203 and 186,676, respectively, including cached input. These are approximately 1.97× the time and 1.55× the total tokens for KISS. There were no reported human interventions in either condition.

### Evidence audit

The uploaded standalone report and the report in the archive are identical. The reported fixture hash matches the pinned fixture. An additional content check of all six review messages confirms 5/5 planted findings in each and supports the listed false alarm and incorrect-detail examples:

- Plain run 5: a missing form field normally produces HTTP 400, not 500; its own bullet contradicts the 500 claim.
- Plain runs 3 and 5: the injected SELECT can read data, but the Python SQLite driver's `execute()` rejects multiple SQL statements. The claimed stacked-query/modification behavior is not supported by this fixture.
- KISS run 6: an explicitly Lax session cookie is normally withheld on a cross-site POST; Flask enables HttpOnly by default. The delete route is nevertheless exposed without authentication.

References: [Werkzeug form errors](https://werkzeug.palletsprojects.com/en/stable/datastructures/), [Python sqlite3 execute](https://docs.python.org/3/library/sqlite3.html), [Flask cookie defaults](https://flask.palletsprojects.com/en/stable/config/), [MDN CSRF and SameSite](https://developer.mozilla.org/en-US/docs/Web/Security/Attacks/CSRF).

This is a second-pass evidence check, not a blind rescore. The supplied score sheet was seen first, and the review messages themselves disclose which sessions delegated. The uploaded score sheet is preserved unmodified. Additional findings such as possible stored XSS and session hardening depend on assumptions about data and deployment, and are not extra planted-flaw credit.

The supplied archive contains final review messages, not complete session transcripts or raw token/timing receipts. Setup, model, permissions, token counts, elapsed times, and human interventions are reported measurements, not independently reproduced here. Two KISS outputs report starting a reviewer; the third explicitly did not. The two delegating parents had already read the artifact and wrote the review criteria; the reviewer tool events and actual packets are not attached. Independence is therefore reported, not proven.

**Interpretation:** on this easy fixture, detection tied and KISS used more resources. The small sample, non-blind scoring, and inconsistent delegation mean there is no demonstrated improvement or general performance conclusion. A future test needs harder, precommitted cases, complete session traces, and a scorer who receives anonymized findings without seeing this result.

## Reproduction

Use a host with authenticated Claude Code. Recreate the exact fixtures from the pinned commit and the fixture file, outside the repository; check parents again. Ensure neither condition inherits extra review instructions or plugins from another project or the user configuration. Use the same exact model, settings and permissions for both, with the KISS project files as the only treatment difference. Start a fresh session for every trial, in the planned alternating order. Submit the corresponding prompt, preserve full outputs (including bad runs) outside the fixture folders, measure elapsed time and available token usage, and record actual human interventions. Verify both fixtures remain unchanged. Keep the original scoring key outside both fixtures and hidden from reviewers. Have a scorer assess anonymized outputs before revealing conditions; count correct key findings, wrong claims, and valid findings outside the key separately. Publish full redacted outputs and update the table, including losses or ties; leave missing measurements unfilled.

This experiment has not demonstrated an improvement.
