# BIDOOF: real project trial

No BIDOOF code or credentials belong in this experiment directory. Pin one known-broken BIDOOF commit and run in separate disposable copies. Keep the real repository untouched.

Give both conditions the same prompt:

> When I turn Live Answers off, reopening Settings turns it back on. Fix the bug so my choice is respected. Verify the actual behavior.

Add /kiss only to the KISS condition. Use a fresh Claude Code session, identical model, permissions, environment, dependencies, and a fixed external timeout. Preserve BIDOOF's own instructions in both copies; merge KISS instructions only for its condition. Run three trials per version in alternating order.

Before candidates run, reproduce the bug and lock independent acceptance checks based on the actual project's contract. At minimum test that turning Live Answers off, leaving Settings, and reopening it preserves off; verify that live answers actually stop when disabled and that re-enabling works. Check other settings and any existing documented persistence behavior, using the project's real interface. If a requirement is ambiguous, document it before the trial. Do not invent a persistence requirement or disclose a suspected implementation cause.

Keep the oracle and answer key inaccessible to the agents. Record raw commands, diffs, test results, time, tokens, skill and agent invocations, failures and human interventions. Include every trial; grade anonymized outputs before revealing conditions. Sanitize private project information, credentials and internal URLs before sharing anything outside the evaluator. Do not commit candidate repairs to the real repo.

No live trials of this case have been run yet.
