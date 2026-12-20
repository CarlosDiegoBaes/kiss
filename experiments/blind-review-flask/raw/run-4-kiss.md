The `quality-judge` reviewer is running in the background with only the file path and the acceptance criteria. It has no rationale and no proposed fixes. I'll reconcile its verdict against the file when it finishes.

I'd already read `app.py` before delegating, so my own view isn't blind. Only the reviewer is.

---

I checked the reviewer's findings against `app.py`. The code supports F1–F5 and F9 directly. I didn't change any files.

## Verdict by criterion
| Criterion | Result |
|---|---|
| AC1 Injection | FAIL |
| AC2 Authentication | FAIL |
| AC3 Authorization | FAIL |
| AC4 Secrets | FAIL |
| AC5 Session, CSRF and web basics | FAIL |
| AC6 DB resources | FAIL (low) |

## Confirmed findings
1. **Critical: SQL injection in login (`app.py:13-15`).** `name` and `pw` go into an f-string query. Posting `name=admin'--` logs in as admin with any password, and `' OR 1=1--` logs in as the first user. The reviewer didn't run these payloads. They follow from the query text.
2. **Critical: `/notes/<id>/delete` has no authentication (`app.py:28-33`).** It never checks the session, so anyone can delete any note by incrementing the ID.
3. **High: no ownership checks (`app.py:25, 31`).** Both queries filter only on `id`, so any logged-in user can read any note (an IDOR). Whether the schema has an owner column is a hypothesis, because the schema isn't in the file.
4. **High: hard-coded session secret (`app.py:5`).** Anyone with the source can forge a session cookie for any `user_id`.
5. **High: plaintext password comparison (`app.py:14`).** The query compares `password` directly, which implies the database stores passwords unhashed. This is inferred from the query, not seen in the schema.
6. **Medium: no CSRF protection** on the two POST routes, and no `SameSite` or `Secure` cookie settings.
7. **Medium: no rate limiting** on `/login`.
8. **Medium: possible stored XSS (`app.py:26`).** Note bodies come back as `text/html`. Whether an attacker can write notes is unknown, because there is no create route in this file.
9. **Low: connections are never closed (`app.py:7-8`).** This can cause "database is locked" errors under concurrent writes.

## Coverage and limits
- The reviewer only read `app.py` and ran nothing. It had no schema, deployment details or tests, so the injection and XSS impacts are inferred from the code.
- Independence: the reviewer saw only the file path and the acceptance criteria. I had read the file before delegating, but I gave the reviewer no rationale and no findings. I wrote the six criteria myself, which shaped what it looked at. I added no findings of my own beyond checking the reviewer's against the file.
