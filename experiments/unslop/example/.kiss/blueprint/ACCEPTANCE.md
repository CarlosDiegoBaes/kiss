# Acceptance contract (proposed checks, not executed)

| Check | Requirements | Setup / action | Observable pass / adverse case | Method |
| --- | --- | --- | --- | --- |
| A1 | R1 | Fresh isolated database; POST allowed kind + unique key twice, then changed payload with same key | 201, 200 same ID, 409; count remains one | Integration |
| A2 | R1, R5 | POST missing key, invalid kind, command string | 400; no persisted job, command never executes | Integration |
| A3 | R2 | Enqueue success and failure fixtures, contend for one claim | States follow D4; one claim/attempt, bounded failure summary | Integration |
| A4 | R3 | Retry failed job, then retry queued/running/succeeded and unknown IDs | Valid transition and same ID; 409/404 for invalid states/ID | Integration |
| A5 | R4 | Persist running and queued jobs; restart isolated process | Running becomes failed/interrupted, queued retained; no automatic replay | Runtime |
| A6 | R5 | Invalid origin/session/CSRF token on mutation; inspect listener | Mutation rejected without state change; loopback binding only | Runtime |
| A7 | R5 | Keyboard walkthrough with empty/loading/list/error states | Labels, focus, accessible feedback and successful retry journey | UI/manual |
| A8 | R2, R4 | Force transaction failure in isolated fixture | No partial state transition; safe surfaced error | Integration |
| A9 | R1-R5 | Inspect real interfaces and dependencies against D1-D8; run original checks | No direct UI database access or unapproved external service; all essential outcomes pass | Review/runtime |

Independent review should reference original R/A IDs and actual check results. No commands are locked until an implementation stack and acceptance oracle are agreed. Do not claim pass based on these proposed checks.
