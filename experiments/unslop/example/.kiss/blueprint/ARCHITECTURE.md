# Architecture

| ID | Component | Owns / contract | Requirements |
| --- | --- | --- | --- |
| C1 | Browser UI | Submit/list/retry through C2 only; render states and safe errors; no SQL | R1-R5 |
| C2 | HTTP service | Validate inputs/origin/session; transactional writes/read from C4; expose interfaces I1-I3 | R1, R3, R5 |
| C3 | Single local worker | Claim pending jobs atomically via C4; run allowlisted demo handler only; write final state and recover interrupted records on startup | R2, R4 |
| C4 | SQLite store | jobs table; unique request_key, allowed states; atomic conditional state transitions | R1-R4 |

**Interfaces:** I1 POST /jobs accepts request_key and allowed kind; 201 new, 200 identical replay, 409 changed payload, 400 invalid. I2 GET /jobs returns IDs, safe state/attempt/error summaries. I3 POST /jobs/{id}/retry returns 200 if failed, 409 otherwise, 404 unknown. Mutations require origin/session/CSRF checks; errors are bounded safe JSON. Same-origin UI receives a session-specific token without embedding long-lived secrets.

**Data:** jobs(id PK, request_key UNIQUE, kind, status, attempts, error_summary nullable). Attempt increments only on queued -> running. C2 and C3 must use conditional transactions; UI never accesses C4 directly. Running -> failed on startup, then worker starts; no silent automatic retries. One server instance/worker; no external queue, arbitrary execution or remote binding.

**Failure/recovery:** preserve SQLite transaction integrity if concurrent retry/claim occurs; on database error surface a safe failure and do not claim a state transition. On restart mark interrupted jobs failed before worker claims new jobs. Refer to D1-D8, checks A1-A9.
