# optional command evidence runner

Python 3.11+, no dependencies. Run approved commands sequentially and collect JSON evidence; this is not a sandbox or semantic test oracle.

## Plan

Create a reviewed plan with relative input files, requirements and linked checks. Lock acceptance tests after defining the oracle, not implementation files that need repair.

```json
{
  "requirements": {"R1": "Reject invalid input"},
  "inputs": ["src/validation.py", "tests/test_validation.py"],
  "locked_inputs": ["tests/test_validation.py"],
  "checks": [
    {
      "id": "tests",
      "requirements": ["R1"],
      "argv": ["python", "-m", "unittest", "discover", "-s", "tests", "-v"],
      "must_match": "Ran [1-9][0-9]* tests?",
      "must_not_match": "skipped=[1-9]",
      "timeout_seconds": 60
    }
  ]
}
```

Adapt commands and patterns to the actual framework. Optional `must_match` and `must_not_match` are Python regexes, validated before any check runs and searched against combined UTF-8 stdout/stderr (not just the receipt tail). A missing required pattern or matching forbidden pattern fails even when the command exits zero. If combined output exceeds 8 MiB, pattern evidence is unknown. For unittest, match the nonzero skip count, not the word `skipped` in test names. Without patterns, exit zero is only command evidence, not proof tests executed.

## Baseline and repair

```sh
python3 .claude/skills/verify-everything/verify.py --root . --plan /path/to/plan.json > /path/to/baseline.json
python3 .claude/skills/verify-everything/verify.py --root . --plan /path/to/plan.json --baseline-receipt /path/to/baseline.json
```

Keep the original receipt outside the editable project tree, even if its checks failed. `locked_inputs` must be a subset of `inputs`; repair runs compare them against the original receipt and reject changed/deleted files before executing checks. Ordinary declared implementation files may change between runs, but no declared inputs may change during a run. `--baseline-receipt` also checks the original plan digest. `--expect-plan-sha256` remains supported; with locked inputs it requires the baseline receipt. The runner cannot protect or authenticate the baseline itself: retain and reuse it, rather than replace it. A deliberately revised oracle needs the review described in [the completion gate](SKILL.md).

## Receipt

- Exit 0: all linked checks and configured output patterns pass; declared inputs are stable.
- Exit 1: at least one command returned nonzero or an output pattern failed.
- Exit 2: invalid plan/baseline, changed locked inputs, timeout, missing command or inconclusive evidence. Handled interruptions return 128 plus the signal number and an unknown receipt.
- The receipt includes plan/input digests, check exit codes/status, pattern results, timing and output hashes. `--include-output` adds local tails (up to 4,000 bytes per stream). Check for sensitive material before sharing; don't commit private plans or receipts.
- Checks use argument arrays without an implicit shell, no stdin and a default 120-second timeout. On every check exit (success, failure, timeout or handled interruption), POSIX terminates its isolated process group; Windows uses a kill-on-close Job Object, with a gated launcher that starts the command only after assignment. Cleanup failure stops later checks. On POSIX, uncatchable SIGKILL and descendants deliberately leaving the group are not covered; independently launched processes are outside either mechanism.
- Only declared files and configured patterns are checked. Inspect whether the tests actually exercise the acceptance criteria; a forged output or tautological assertion can still pass. Do not run untrusted plans or treat them as authorization for external or destructive actions.

## Optional task completion gate

Use this for a task that must pass a known set of checks. Keep the normal settings unchanged for everyday work. Start with an approved plan and the original baseline receipt as described above, held outside the project. Choose the exact task name before implementation (for example, "Verify feature"). Merge a TaskCompleted command hook into your local Claude Code settings, substituting real absolute paths and a suitable Python executable:

```json
{
  "hooks": {
    "TaskCompleted": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python \"$CLAUDE_PROJECT_DIR/.claude/skills/verify-everything/task_gate.py\" --task-subject \"Verify feature\" --root \"$CLAUDE_PROJECT_DIR\" --plan \"/approved/plan.json\" --baseline-receipt \"/approved/baseline.json\" --receipt \"/approved/latest.json\"",
            "timeout": 300
          }
        ]
      }
    ]
  }
}
```

Use the shell syntax appropriate to your platform and a timeout longer than the full check plan. The hook runs the existing runner only when Claude tries to mark that exact task complete. A failing or unknown result exits 2, which blocks task completion. A passing result exits 0. Unrelated tasks run no checks. Inspect the latest receipt and hook outcome together. Once the project and receipt paths are validated, the gate invalidates any previous receipt before running checks. Errors before that point can still leave an older receipt untouched.

The [Claude Code hooks reference](https://code.claude.com/docs/en/hooks#taskcompleted) describes the event and exit code. This is not a global release gate or a permissions sandbox. It does not catch a session that never marks the selected task complete, or protect a gate or baseline from someone with write access. Only enable it with explicit approval of the plan and command. Disable it or report the task as blocked if repair cannot finish within the agreed budget.
