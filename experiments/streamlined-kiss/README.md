# Streamlined KISS

Simple work should stay simple. Deep work should earn the extra time and tokens.

The [first live follow-up](RESULTS.md) tied plain Claude on the jobs API but cost more. Independent review ran in all three explicit requests, so keep that change. The task hook went unused; keep it out of the active framework. Its implementation remains in [5a8fc2b](https://github.com/CarlosDiegoBaes/kiss/commit/5a8fc2bb00fcb3ff748618a35f66e528ae5e2a40).

## Next test

Compare plain Claude Code, KISS at 5a8fc2b, and the shorter routing revision. Use the same model, settings, permissions, starting files and prompt, except for explicit skill invocation. Rotate the order and run at least three fresh sessions per condition.

| Task | Acceptance |
| --- | --- |
| Edit one known label | Correct change, focused verification, no unrelated edits or delegation |
| [Flask review](../blind-review-flask/README.md) | Five planted flaws, no edits, actual independent reviewer for explicit blind review |
| [Jobs API repair](queue-case/README.md) | Six unchanged acceptance checks; symptom-only prompt for all conditions |

Keep raw session traces, command and token receipts, and actual wall time, including hangs and failed runs. Use the same external trial timeout for every condition. Record interventions, checks, skills opened and reviewer starts. Hide the condition before grading; keep the locked oracle outside the candidate environment.

## When to keep it

Keep the small direct path only if it matches acceptance while reducing unnecessary work. Compare cost and time among equally correct runs. A missing reviewer is not an independent review. Do not claim a performance gain because a configuration or unit test passes.

The jobs oracle rejects the seeded implementation (3/6), accepts the reference repair (6/6), and rejects a modified oracle. That is evidence of the test, not the agent. The shorter routing revision has not yet been tested on live Claude Code.
