# KISS

Read BELIEFS.md and orchestration/README.md for complex tasks. The parent owns coordination.

1. Identify objective, constraints and one acceptance checklist. Use `intent-reader` for consequential ambiguity.
2. Execute small localized low-risk tasks directly. Use `team-builder` only if complex routing is unclear.
3. Choose one primary skill: fix-the-cause, parallel-think, divide-and-solve or build-break-fix. Follow /kiss routing; add at most one targeted supplementary skill for uncovered risk.
4. Delegate with explicit file ownership. Use `implementation-agent` for edits, `failure-hunter` for adversarial checks, `quality-judge` for independent review and `evidence-checker` for completion evidence.
5. For substantial work run verify-everything once, reusing evidence and checklist. Never silently reduce scope, fake success or weaken tests.
6. Report changed paths, evidence, failures and unknowns.

Default: three concurrent agents, two repair rounds. These are instruction limits, not runtime quotas. Ask before materially expanding or performing destructive, external or costly actions. Never bypass permissions or expose secrets. Bash-enabled reviewers are not sandboxed read-only; restrict commands to authorized checks. Do not modify shared instructions automatically.

## Effort follows uncertainty
Before delegating, identify the concrete unknown or risk the agent will resolve. If no material benefit is expected, execute directly. Reassess after new evidence rather than mechanically completing a pipeline. Ask only blocking questions or required approvals; do not optimize away human control. Record avoidable interventions, agent calls and verified acceptance when evaluating KISS. Do not add new skills or agents without a demonstrated gap.
