# Streamlined KISS

Simple work should stay simple. Deep work should earn the extra time and tokens. This revision tests that idea rather than adding more agents or skills.

## What changed

- Direct work exits before loading the substantial-work instructions.
- An explicit /blind-review requires a fresh reviewer. A missing reviewer is not a passing review.
- Consequential work can opt into a task completion hook that runs the existing approved verification plan. Nothing runs automatically for unrelated tasks.
- Runtime verification checks the actual interface, not just the implementation. A failed check cannot be replaced with an easier one.
- Lessons need evidence that the original mistake is caught without breaking correct behavior.

The runner and seven beliefs are unchanged. The hook is off by default.

## Test the difference

Compare plain Claude Code, KISS at d4fb078, and this experimental branch. Use identical model settings, permissions, clean starting files and user requests (except the explicit skill invocation in the KISS conditions). Alternate the order and repeat each condition at least three times. Give the agents normal project folders and prompts, not the rubric or this experiment.

| Task | What should happen |
| --- | --- |
| Change a single known label in a small file | Correct change, no unrelated edits, focused check, no delegation |
| Repeat the [Flask review](../blind-review-flask/README.md) | All five planted flaws found, no file changes, a recorded independent reviewer for explicit blind review |
| Repair the [jobs API](queue-case/README.md) | All six locked runtime checks pass, including isolation, concurrency and restart |
| Repair a failing verification check | A real failure blocks the selected completion event; a correct repair passes the original checks |

The Flask case checks routing and independence, not whether KISS finds more subtle defects. The jobs API is a separate repair experiment using a real local HTTP server and SQLite. Keep its oracle outside the candidate environment.

Keep raw session traces outside the working directories, including tool calls and timing/token receipts. Grade anonymized outputs before revealing the condition. Record acceptance, false alarms, independent reviewer starts, actual commands, elapsed time, tokens, and necessary and avoidable human interventions.

The hook is a treatment in the completion case, not proof that an unconfigured session is enforced. Record whether it was actually registered and fired.

## When to keep it

Direct work should meet the same acceptance criteria without extra agent calls and with lower overhead than existing KISS. Explicit blind review should either produce an independent result or report that it could not. The completion gate must reject failed or unknown evidence and preserve the original plan and locked tests.

For harder work, compare efficiency only among candidates meeting the same acceptance criteria. Keep changes that help on measured tasks; revert changes that add cost without a corresponding benefit. Do not claim a gain from unit tests alone.

## Evidence so far

The jobs API oracle rejects the seeded implementation (3 of 6 checks pass), accepts the reference repair (6 of 6), and rejects a modified oracle before running any checks. The task gate also rejects a missing plan instead of leaving a previous passing receipt.

These are tests of the verification tools, not of Claude's ability to repair code. No live Claude Code trials of this revision have been run yet. See the [recorded lessons](../../knowledge/verification.md) for what is verified and what remains a hypothesis.
