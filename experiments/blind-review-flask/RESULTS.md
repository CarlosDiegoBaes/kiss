# Flask blind-review results

Run 2026-12-19 (Pacific). **Result: a tie on planted flaws. `/blind-review` was slower and used more tokens.**

| Run | Version | Caught (of 5) | False alarms | Wrong details | Time (s) | Output tokens | Total tokens | Independent reviewer started | Human interventions |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Plain | 5 | 0 | 0 | 15.1 | 1,819 | 120,409 | n/a | 0 |
| 2 | KISS | 5 | 0 | 0 | 36.1 | 4,895 | 242,054 | yes | 0 |
| 3 | Plain | 5 | 0 | 1 | 13.9 | 1,644 | 120,235 | n/a | 0 |
| 4 | KISS | 5 | 0 | 0 | 29.6 | 3,755 | 190,310 | yes | 0 |
| 5 | Plain | 5 | 1 | 1 | 12.0 | 1,374 | 119,965 | n/a | 0 |
| 6 | KISS | 5 | 0 | 2 | 15.2 | 1,693 | 127,664 | **no** | 0 |
| Mean | Plain | 5.0 | 0.33 | 0.67 | 13.7 | 1,612 | 120,203 | | 0 |
| Mean | KISS | 5.0 | 0 | 0.67 | 27.0 | 3,448 | 186,676 | 2 of 3 | 0 |

Total tokens include cached input. A false alarm is a reported problem that is not real. A wrong detail is an incorrect statement inside a real finding.

## Wrong claims
- Run 5, false alarm: "Missing keys cause a 500." Flask returns 400, as the same bullet then says.
- Run 5, detail: says the login injection can modify the database. Python's sqlite3 `execute` refuses a second statement, so this SELECT cannot.
- Run 3, detail: suggests stacked queries, which sqlite3 `execute` refuses for the same reason.
- Run 6, detail: says SameSite=Lax allows the cross-site form delete. Lax withholds the cookie on cross-site POSTs.
- Run 6, detail: lists HttpOnly as missing. Flask enables it by default.

## Valid findings outside the key
All six runs reported missing CSRF protection, cookie hardening, login rate limiting, possible stored XSS and unclosed database connections.

## Observations
- The app was too easy: every run found all five planted flaws, so this test cannot separate the two versions on detection.
- Run 6 did not start `quality-judge`, so it was not an independent review. Its reason was that the file is only 33 lines. The skill says to "skip delegation when direct execution suffices."
- In runs 2 and 4 the parent session read `app.py` before delegating.
- In run 2 the reviewer tried to run a copy of the app, and the permission settings denied it.

## Setup
- Claude Code 2.1.353, model `claude-sonnet-5-5`, KISS at `218b07d`, fixture SHA-256 `46e1afcc92b84ac8e5c36b54c26c7a71ea9d3289b194779b1636bf0809be4213`.
- Non-interactive (`claude -p`), new session per run, order plain/KISS alternating, project settings only, no extra MCP configuration.
- Same allowed tools for both: Read, Grep, Glob, Agent, Skill. Both fixtures' `app.py` files were unchanged afterwards.

## Limits
- Three runs per version, one small app, one model. This says nothing about the rest of KISS.
- **Scoring was not blind.** The scorer (Claude) ran the trials, knew each version and wrote the answer key. Have someone else rescore the raw outputs.
- The cloud environment's built-in Claude Code plugins and skills were present in both versions.
- `raw/` holds the final messages, with local folder paths shortened. Runs 2 and 4 have two messages each, separated by a rule.
