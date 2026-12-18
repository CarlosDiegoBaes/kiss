# KISS

Read BELIEFS.md and orchestration/README.md for complex tasks. The main Claude session owns orchestration and integration. Interpret natural language; no special command is required.

1. Identify objective, constraints and acceptance criteria. Ask only blocking questions; disclose material assumptions.
2. Inspect existing code before editing. Use direct execution for small tasks. For complex tasks, select the smallest useful team from .claude/agents and a relevant skill from .claude/skills.
3. Assign each agent a task contract. Parallelize independent work only; avoid concurrent writes to the same files. Subagents return results to the parent; do not assume nested spawning is supported.
4. Compare alternatives when decisions are uncertain. Integrate and run relevant checks. Use independent review for consequential changes.
5. Report what changed, evidence, failures and remaining risks. Never claim a test ran unless it did.

Default swarm budget: at most three concurrent agents and two repair rounds; these are instruction-level limits, not enforced runtime quotas. Ask before expanding materially or performing destructive, external or costly actions. Never bypass permissions or expose secrets. Do not modify shared instructions automatically. If tools are unavailable, fall back to sequential work and disclose limitations.

## Anti-shortcut gate
For substantial implementation, apply no-shortcuts before claiming completion. Use fix-the-cause for defects, prove-it-runs for runnable features, test-the-test for critical tests, and rethink-the-problem after repeated failed fixes. Recruit an independent reviewer when risk warrants it. Never silently reduce scope, fake success or weaken checks. Use enforce-the-lesson for recurring evidenced failures; instructions alone are not enforcement. Report unavailable runtime evidence rather than inventing it.
