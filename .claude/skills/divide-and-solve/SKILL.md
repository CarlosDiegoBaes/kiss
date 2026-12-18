---
name: divide-and-solve
description: "Use for independent deliverables; skip inseparable work."
---

# divide-and-solve

## Prerequisites
Acceptance criteria, repository map, baseline and budget.

## Procedure
1. Start `problem-splitter` to map dependencies and file scopes.
2. Assign one writer per file; parent owns shared schemas, interfaces and lockfiles.
3. Freeze contracts; send only relevant context and exclude secrets.
4. Start `implementation-agent` instances for disjoint scopes; use isolated worktrees if available.
5. Collect diffs and evidence; preserve verified work and reassign failed scope once.
6. Merge prerequisites, consumers, then shared integration changes; inspect overlap.
7. Run integration checks using the shared checklist.

## Prevent the default mistake
Separate agents do not imply separate filesystems; never allow overlapping writes or discard verified work.

## Proof
Ownership map, dependency order, diffs and integration output.

## Stop and report
Stop when integrated or blocked; report conflicts and recovery attempts.
