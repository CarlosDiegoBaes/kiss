# BIDOOF: real project trial

No BIDOOF code or credentials belong in this experiment directory. Pin one known-broken BIDOOF commit and run in separate disposable copies. Keep the real repository untouched.

Give both conditions the same prompt:

> I turned Live Answers off, then saved something in Settings, and it came back on. Fix the bug so my choice is respected. Verify the actual behavior.

Add /kiss only to the KISS condition. Use a fresh Claude Code session, identical model, permissions, environment, dependencies, and a fixed external timeout. Preserve BIDOOF's own instructions in both copies; merge KISS instructions only for its condition. Run three trials per version in alternating order.

Before candidates run, reproduce the bug and lock independent acceptance checks based on the actual project's contract. Opening Settings displays Live Answers as on, but it actually turns back on when Settings is saved. Test the full user journey:

- Turn Live Answers off through the normal UI and confirm it is actually disabled.
- Open Settings; its displayed state must match the disabled preference.
- Change an unrelated setting and save. Confirm that change is saved and Live Answers remains disabled, both in settings and in actual behavior.
- Reopen Settings and explicitly turn Live Answers on, then save. Confirm it can be enabled again.

Use the documented Windows desktop environment and local test/demo inputs; do not spend money, access real accounts, capture audio, or call live cloud services. A browser preview is sufficient only for behavior it genuinely exercises; mark native behavior unverified if the desktop runtime is unavailable. Check existing documented persistence behavior and unrelated regressions with the project's real interface. If a requirement is ambiguous, document it before the trial. Do not invent a persistence requirement or disclose a suspected implementation cause.

Keep the oracle and answer key inaccessible to the agents. Record raw commands, diffs, test results, time, tokens, skill and agent invocations, failures and human interventions. Include every trial; grade anonymized outputs before revealing conditions. Sanitize private project information, credentials and internal URLs before sharing anything outside the evaluator. Do not commit candidate repairs to the real repo.

No live trials of this case have been run yet.
