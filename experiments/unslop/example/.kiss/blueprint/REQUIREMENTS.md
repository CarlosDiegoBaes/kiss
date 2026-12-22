# Requirements

| ID | Actor / trigger | Expected behavior | Adverse case | Priority |
| --- | --- | --- | --- | --- |
| R1 | U1 submits predefined demo job | Accept exactly one job per unique request key; show queued state and job ID | Invalid kind or missing/invalid key -> 400; same key with changed payload -> 409 without altering existing job | Essential |
| R2 | Worker C3 claims a queued job | Atomically transitions queued -> running -> succeeded or failed, retaining attempt and safe failure summary; U1 can view state | Duplicate claim or invalid transition does not create a second execution | Essential |
| R3 | U1 retries failed job | Atomically transition failed -> queued, increment attempt at next claim, retain job identity | Retry on queued/running/succeeded -> 409; unknown job -> 404 | Essential |
| R4 | Process restarts | Persist records and mark previously running jobs failed/interrupted before resuming queued jobs | No silent replay of interrupted job; operator must retry explicitly | Essential |
| R5 | U1 uses dashboard/API | Bind loopback; require intended-origin and session/CSRF protection for mutations; validate predefined kinds; show loading, empty and error states, provide keyboard controls | Reject disallowed origin/token or arbitrary command, leak no raw exception/secret | Essential |

These are proposed requirements, not factual descriptions or approved constraints.
