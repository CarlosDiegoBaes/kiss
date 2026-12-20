I reviewed `app.py` (34 lines) and changed nothing. These are the problems, most severe first.

## Critical

**1. SQL injection in `/login` (lines 13–15)**
- The query is built with an f-string from `name` and `password`.
- Submitting `name=admin'--` (any password) turns the query into `... WHERE name='admin'--' AND password=''`. That logs you in as any user without a password.
- `' OR '1'='1` logs you in as the first user in the table.
- The same hole allows data extraction with `UNION` queries.
- **Fix:** use a parameterized query: `execute("SELECT id FROM users WHERE name=? AND password=?", (name, pw))`.

**2. Missing authentication on `/notes/<id>/delete` (lines 28–33)**
- The route never checks `session`. Anyone, including anonymous users, can delete any note by POSTing to it.
- Note IDs are sequential integers, so an attacker can wipe the whole table with a loop.
- **Fix:** require `session["user_id"]` and return 401 otherwise.

## High

**3. Broken object-level authorization (IDOR) in `read_note` and `delete_note`**
- Even in `read_note`, which does check for a login, any logged-in user can read any note by changing the ID.
- Nothing ties a note to its owner. This assumes the `notes` table has an owner column, which I couldn't see.
- **Fix:** filter by owner, e.g. `WHERE id=? AND user_id=?`, in both routes.

**4. Hardcoded, guessable `secret_key` (line 5)**
- `"notes-app-2026"` is short and guessable, and it sits in source control.
- Anyone who has it can forge session cookies, for example `{"user_id": 1}`. That bypasses authentication completely.
- **Fix:** load a random key from an environment variable or secrets store (`secrets.token_hex(32)`). Rotate the current key, since it should be treated as compromised.

**5. Passwords compared in plaintext (line 14)**
- The query matches the `password` column directly against the input, so passwords appear to be stored unhashed.
- A database leak, or the injection in #1, exposes every credential.
- **Fix:** store hashes (`werkzeug.security.generate_password_hash` or argon2/bcrypt) and verify them with `check_password_hash`, looking the user up by name only.

## Medium

**6. No CSRF protection on state-changing POSTs (`/delete`, `/login`)**
- Authentication is a session cookie, so a malicious site can make a logged-in user's browser send the delete request.
- Once #2 is fixed, this is the remaining way to trigger deletes.
- **Fix:** use CSRF tokens (Flask-WTF `CSRFProtect`) and set `SESSION_COOKIE_SAMESITE="Lax"`.

**7. Session cookie flags not hardened**
- `SESSION_COOKIE_SECURE` isn't set, so the cookie can travel over plain HTTP. `HttpOnly` is on by default in Flask, but `SameSite` isn't set.
- **Fix:** set `SESSION_COOKIE_SECURE=True` and `SESSION_COOKIE_SAMESITE="Lax"`.

**8. No brute-force or rate limiting on `/login`**
- Attempts are unlimited, and the 401 response gives no lockout.
- **Fix:** add rate limiting (Flask-Limiter) and consider lockout or backoff.

## Low / hygiene

**9. XSS risk in `read_note` (line 26)**
- It returns the raw note body, which Flask serves as `text/html`. If note content is user-supplied, stored HTML or script runs in the viewer's browser.
- **Fix:** return it with `mimetype="text/plain"`, or escape it or render it through a template with autoescaping.

**10. Database connections are never closed (lines 7, 13, 25, 30)**
- `db()` opens a new connection on every call and never closes it. Under load this leaks file handles.
- **Fix:** use `with` / `contextlib.closing`, or a per-request connection closed in `teardown_appcontext`.

**11. Smaller issues**
- `row[0] if row else abort(404)` works but is unclear.
- No session fixation or regeneration on login. Flask's signed-cookie sessions limit the impact, but calling `session.clear()` before setting `user_id` is good practice.
- There's no logout route.

## Suggested fix order
1. Parameterize the login query (#1).
2. Add auth and ownership checks to delete and read (#2, #3).
3. Replace the secret key and rotate it (#4).
4. Hash passwords (#5).
5. Add CSRF protection, cookie flags and rate limiting (#6–#8).

I only had `app.py`. The `notes.db` schema and any other files could change the details, for example whether notes have an owner column or how passwords are stored. I can draft a patched version when you want one.
