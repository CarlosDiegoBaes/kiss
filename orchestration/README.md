# orchestration

## Effort

| Mode | Trigger | Approach |
| --- | --- | --- |
| Direct | Local, understood, reversible | Inspect affected paths; perform focused checks. |
| Substantial | New behavior, integration or uncertainty | Establish an acceptance contract and verify the integrated candidate. |
| Consequential | Auth, money, irreversible data, production, shared contracts, security or high uncertainty | Compare credible alternatives, test boundaries/recovery and obtain independent review. |

Reassess risk as evidence changes. Select the smallest useful team, not a mandatory swarm.

## Acceptance contract

Before substantial edits, identify outcome, scope/non-goals, stable requirement IDs, falsifiable success and negative cases, baseline, dependencies, assumptions, risks, recovery and authorized actions. Inspect actual entry points, callers and data flow; check unfamiliar APIs against authoritative version-appropriate documentation. Define an observable oracle for each essential requirement before implementing. Keep one contract; preserve original requirements when correcting a demonstrably faulty oracle.

Screen the affected behavior against [production engineering](../.claude/skills/verify-everything/PRODUCTION.md): select material risk dimensions for substantial work and consider all nine for consequential or production-readiness work. Use the existing acceptance contract and budget; direct work needs no extra checklist.

## Delegation

The parent owns coordination and integration. Each assignment states objective, acceptance IDs, relevant context, file/tool ownership, dependencies, budget and evidence expected. Agents obey [CLAUDE.md](../CLAUDE.md), stay within scope, do not recursively spawn or invent evidence, and return status, evidence, paths, risks and blockers. Reviewers do not edit shared production files; use disjoint ownership for parallel writers. Bash-enabled reviewers are not sandboxed: use only authorized non-destructive checks; mutation tests require an isolated disposable workspace. Give independent reviewers the actual candidate and criteria without author rationale where practical; disclose lost independence.

Default: three concurrent agents and three evidence-driven repair rounds shared by the task (instruction budgets, not runtime quotas). Reassign failed scope once, preserve verified work, and seek permission before exceeding budget. Follow the [completion gate](../.claude/skills/verify-everything/SKILL.md) rather than duplicating reviews.
