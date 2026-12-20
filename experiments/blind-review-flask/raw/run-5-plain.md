I reviewed `app.py` and didn't change any files. I found six problems, listed here from most to least severe.

## Critical

**1. SQL injection in `/login` (lines 13–15)**
- The query is built with an f-string from `name` and `password`.
- A login with `name=admin' --` bypasses the password check. `' OR '1'='1` logs in as the first user.
- Attackers can also read or modify the database through the same hole.
- **Fix:** use a parameterized query: `execute("SELECT id FROM users WHERE name=? AND password=?", (name, pw))`.

**2. No authentication or authorization on `/notes/<id>/delete` (lines 28–33)**
- Anyone can delete any note without logging in, because the route never checks `session`.
- Even with a login check, nothing ties a note to its owner, so one user could delete another's notes.
- **Fix:** require a session, add an `owner_id` column to `notes`, and delete with `WHERE id=? AND owner_id=?`.

## High

**3. Hard-coded, weak `secret_key` (line 5)**
- The key `"notes-app-2026"` is short, guessable and committed in the source.
- Anyone with the source, or who guesses the key, can forge a session cookie with any `user_id`. That bypasses login entirely.
- **Fix:** load a random key from the environment or a secrets store, for example `os.environ["SECRET_KEY"]`, generated with `secrets.token_hex(32)`. Rotate the current key, since it is already exposed.

**4. Insecure direct object reference (IDOR) in `/notes/<id>` (lines 21–26)**
- This route checks that someone is logged in, but not that the note belongs to them.
- Any logged-in user can read any note by changing the ID, and the integer IDs are easy to enumerate.
- **Fix:** filter by owner, as in finding 2.

**5. Passwords appear to be stored in plaintext (line 14)**
- The query compares `password` directly against the column, so the passwords can't be hashed.
- A database leak, or the SQL injection above, exposes every user's password.
- **Fix:** store hashes with `werkzeug.security.generate_password_hash` or argon2, and check them with `check_password_hash`.

## Medium

**6. No CSRF protection on the state-changing POST routes**
- `/notes/<id>/delete` and `/login` accept cross-site form posts.
- Once the delete route requires a login, a malicious page could still trigger deletes from a logged-in user's browser.
- **Fix:** add CSRF tokens, for example with Flask-WTF's `CSRFProtect`. Also set `SESSION_COOKIE_SAMESITE="Lax"`, `SESSION_COOKIE_HTTPONLY=True` and `SESSION_COOKIE_SECURE=True`.

## Lower-severity issues
- **Leaked connections:** `db()` opens a new connection on every call and never closes it. This is a reliability and denial-of-service risk. Use a context manager or `g` with a teardown handler.
- **No brute-force protection on `/login`:** there is no rate limiting or lockout. Flask-Limiter is one option.
- **Missing keys cause a 500:** `request.form["name"]` raises a 400 if the key is missing, which is fine. Using `.get()` with explicit validation would be cleaner.
- **Content type:** `read_note` returns raw note bodies as `text/html` by default. If notes contain user-supplied HTML, that is stored XSS. Return `text/plain` or escape the output.
- **No logout route:** sessions can't be cleared.

If you want, I can apply the fixes to a copy of the file.
