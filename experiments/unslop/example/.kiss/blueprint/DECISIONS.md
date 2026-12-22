# Decisions and work order (proposed)

- ADR1: use one process and SQLite instead of a distributed broker. Simpler deployment and transactions for a single local operator; validate one-instance assumption. If remote/multi-user requirements arise, revisit the architecture and trust boundaries.
- ADR2: conditional updates and unique request keys instead of blind writes or automatic retry. Avoid duplicate claims and hidden changes; interrupted jobs require deliberate retry. Verify contention and restart behavior.
- ADR3: predefined demo handler rather than arbitrary commands. Limits capability and attack surface; this is not a general job execution service.

| Task | Component / requirements | Dependencies | Deliverable |
| --- | --- | --- | --- |
| T1 | C4, R1-R4 | None | Schema, conditional state transitions, storage tests |
| T2 | C2, R1/R3/R5 | T1 | I1-I3 validation and API checks |
| T3 | C3, R2/R4 | T1 | Allowlisted handler, claim, recovery checks |
| T4 | C1, R1-R5 | T2/T3 | UI states and keyboard/error journeys |
| T5 | C1-C4, R1-R5 | T4 | Acceptance A1-A9 and review against D1-D8 |

No prior digest; draft only. Do not choose actual technology versions or claim performance until the target environment is inspected.
