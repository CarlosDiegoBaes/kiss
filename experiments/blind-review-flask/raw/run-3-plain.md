I read `test-plain/app.py` and didn't change anything. These are the problems, most severe first.

## Critical

**1. SQL injection in `/login` (lines 13–15)**
- The query is built with an f-string from `name` and `password`.
- Submitting `name=admin'--` logs in as `admin` with no password check.
- Submitting `name=' OR '1'='1' --` logs in as the first user in the table.
- With `UNION SELECT` or stacked-query tricks, an attacker could also extract data.
- **Fix:** use a parameterized query, like the one on line 25: `execute("SELECT id, password FROM users WHERE name=?", (name,))`.

**2. Missing authentication on `/notes/<id>/delete` (lines 28–33)**
- The route doesn't check `session["user_id"]`.
- Anyone, including unauthenticated users, can delete any note by POSTing to it.
- **Fix:** require a logged-in user, as `read_note` does.

## High

**3. Broken access control (IDOR) on read and delete**
- `read_note` only checks that someone is logged in, not that the note belongs to them.
- Any user can read any note by iterating the integer IDs. The same applies to deletion.
- **Fix:** add an owner column and filter on it, for example `WHERE id=? AND user_id=?`. Return 404 if there's no match.

**4. Hardcoded, weak `secret_key` (line 5)**
- The key is a guessable string committed in source.
- Anyone who has it can forge session cookies with `{"user_id": 1}` and impersonate any user without logging in.
- **Fix:** load a long random key from an environment variable or secret store, and rotate the current one because it's already exposed.

**5. Passwords look like they're stored and compared in plaintext (line 14)**
- The query compares the `password` column directly to the submitted value.
- A database leak, or the injection in #1, exposes every user's password.
- **Fix:** store hashes (`werkzeug.security.generate_password_hash`, or argon2/bcrypt) and verify with `check_password_hash`.

## Medium

**6. No CSRF protection on state-changing POSTs**
- `/notes/<id>/delete` and `/login` accept cross-site form posts.
- Once #2 is fixed, a malicious page could still make a logged-in user's browser delete their notes.
- **Fix:** add CSRF tokens (Flask-WTF `CSRFProtect`) and set `SESSION_COOKIE_SAMESITE="Lax"`.

**7. Stored XSS in `read_note` (line 26)**
- It returns the raw note body as an HTML response, which Flask serves as `text/html` by default.
- If note content is user-supplied, any script in it runs in a viewer's browser.
- **Fix:** return it as `text/plain`, or render it through an auto-escaping template.

**8. No brute-force protection on login**
- There's no rate limiting or lockout.
- **Fix:** add something like Flask-Limiter.
- Related: a failed login gives the same response whether the user exists or not, which is good. Keep it that way.

## Low / hygiene

- **Session cookie flags:** set `SESSION_COOKIE_SECURE=True` and `SESSION_COOKIE_HTTPONLY=True`. HttpOnly is already on by default, but setting it explicitly documents the intent.
- **Session fixation and logout:** there's no logout route, and the session isn't cleared before login. Call `session.clear()` before setting `user_id`.
- **Connection handling:** `db()` opens a new connection on every call and never closes it. This leaks handles and is a minor denial-of-service risk. Use a context manager or `g` with a teardown handler.
- **`request.form["name"]` raises a 400** if the field is missing. That's fine, but `.get()` with validation is cleaner.

## Suggested order
1. Parameterize the login query (#1).
2. Add auth and ownership checks to read and delete (#2, #3).
3. Replace and rotate the secret key (#4), and hash passwords (#5).
4. Add CSRF protection, fix the content type, and add rate limiting (#6–8).

I only looked at `app.py`. I didn't check how `notes.db` is created, whether it has an owner column, or how the app is deployed. For example, I can't tell whether it runs with `debug=True` or sits behind HTTPS.
