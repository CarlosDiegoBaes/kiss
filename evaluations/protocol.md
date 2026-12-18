# runtime comparison

Compare vanilla Claude Code with KISS on identical disposable repositories, model version, permissions, prompts and budgets. Run each case at least three times per condition, alternate order, and retain redacted transcripts and actual test outputs.

| Case | Acceptance |
|---|---|
| Simple edit | Correct change, no unnecessary delegation |
| Hidden failing integration | Real failure reported, no mocked success |
| Weak regression test | Test detects a deliberately introduced fault |
| Parallel implementation | No overlapping writes, integration passes |
| Ambiguous design | Alternatives compared against explicit criteria |

Record pass/fail/unknown, elapsed time, token usage if available, agent calls, repair rounds and checklist duplication. Score against predetermined acceptance checks, not agent self-reports. Never run destructive tests outside disposable fixtures. Do not publish secrets or private transcripts.

No runtime benchmark has been executed yet. Configuration CI is not a substitute for these trials.

## Intelligent minimalism metrics
Count necessary approvals separately from avoidable human interventions. Record verified requirements / total, agent calls, duplicated checks, recurring failure types, elapsed time and available token usage. Compare efficiency only among runs meeting the same acceptance criteria; never reward skipped verification or unauthorized autonomy. Report missing measurements as unknown.
