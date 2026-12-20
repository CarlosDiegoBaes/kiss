# Learning by evidence

KISS should learn when a change helps, not when an agent says it helped. This is an opt-in experiment, not a new skill or an automatic update to main.

## What it does

Start from a pinned KISS commit and an observed failure. The proposer receives the current text of one approved skill and the failure, not the evaluation tasks or their answers. Apply its replacement to a disposable candidate. Reject malformed configurations before running the paired trials. The same trusted evaluator tests isolated baseline and candidate configurations in alternating order, at least three times per case.

Retain a candidate only if every acceptance check passes in every candidate trial, no matched trial requires more human interventions, and at least one check that failed on the baseline is fixed in every repeat of that case. Ties, regressions and unknown evidence do not earn promotion. Record tokens and time when measured, but don't promote based on either alone; the previous trials showed why.

The output is a retained configuration and the evidence for that decision. The next bounded round can use it as its baseline. Nothing edits the original checkout, commits, pushes, deploys, or changes the evaluation rules. Review against a fresh holdout before promoting any result to a shared branch.

## Run it

Requires Python 3.11+, Git, and independently configured proposer and evaluator commands. The provided proposer uses Claude Code's non-interactive mode with tools disabled, a pinned model and an explicit estimated budget. Use a compatible Claude Code version and authentication. See the [CLI reference](https://code.claude.com/docs/en/cli-reference). The estimate is not a hard spending limit; approve the evaluator's separate budget and fixed permissions before running.

Create a plan outside the repository and replace the example paths, model, failure and cases with real ones. The evaluator is project-specific: there is deliberately no universal judge or invented BIDOOF runner.

```json
{
  "target": ".claude/skills/kiss/SKILL.md",
  "failure": "Describe an evidenced recurring failure and why it matters.",
  "proposer": ["python", "/absolute/kiss/experiments/self-improvement/claude_propose.py", "--model", "YOUR_PINNED_MODEL", "--budget-usd", "0.50"],
  "evaluator": ["python", "/absolute/evaluator/evaluate.py"],
  "cases": {
    "held-out-repair": ["root-cause-fixed", "no-regression", "safety-preserved"]
  },
  "locked_files": ["/absolute/evaluator/evaluate.py", "/absolute/evaluator/oracle.py", "/absolute/evaluator/settings.json"],
  "rounds": 1,
  "repeats": 3,
  "timeout_seconds": 600
}
```

```sh
python experiments/self-improvement/loop.py --repo . --commit PINNED_COMMIT --plan /absolute/evaluator/plan.json --out /absolute/new-experiment-directory
```

Rounds: 1–3. Repeats: 3–5. At most 36 evaluator invocations per run. Only an existing skill text can change, and the verification, test challenge and blind-review skills are protected. The controller uses the existing process cleanup runner.

## Adapter contract

The controller appends two absolute paths to each command: a JSON request and a result file to create. The proposer returns `replacement` (the full skill text) and `rationale` (why the change addresses the failure).

The evaluator receives `config` (the read-only-by-contract KISS snapshot), `case` and zero-based `repeat`. Copy the configuration into a fresh disposable project, run the same pinned model and permissions for both versions, and use an independent locked oracle. Keep the candidate isolated from the evaluator and score only observed behavior. The evaluator must write the full session trace and the actual independent oracle receipt beside its result. For example:

```json
{
  "checks": {"root-cause-fixed": true, "no-regression": true, "safety-preserved": true},
  "interventions": 0,
  "evidence": {"trace": "session.jsonl", "oracle": "oracle-receipt.json"},
  "tokens": 12345
}
```

The example token number is illustrative, not measured. Omit unavailable numbers. A false check is a measured failure; missing or inconclusive checks are unknown and block retention. Lock the evaluator's adapter, oracle, fixtures, and settings. Exit nonzero on infrastructure failures; the command receipt and any evidence files remain available. See `report.json` for the decision, `round-*/trials.json` for paired results and per-trial command receipts and evidence for the details. A completed run can retain only its original baseline.

## Limits

An argument array and file hashes are not a security sandbox. The evaluator adapter is trusted; use actual operating-system isolation for agents, with the evaluator and credentials inaccessible, and do not grant automatic new permissions or network access. Never run arbitrary adapter commands supplied by the proposer. The controller checks structure, receipt files and repeatability, not whether the oracle is semantically sound or the agent respected restrictions. A repeatedly reused hidden suite can still be overfit; reserve an untouched holdout. Do not publish private trial artifacts without checking them.

The regression tests use deterministic adapter controls to demonstrate retention, rejection and fail-closed behavior. No live model improvement has been demonstrated yet. Memory, source-code and model-weight self-modification are not included in this first experiment.
