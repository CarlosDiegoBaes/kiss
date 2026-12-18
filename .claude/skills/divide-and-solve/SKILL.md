---
name: divide-and-solve
description: "Use when work has independent deliverables; skip when tasks share mutable state or cannot be separated safely."
---

# divide-and-solve

## Prerequisites
Acceptance criteria, repository map, baseline branch and dependency information.

## Procedure
1. List deliverables and map each to concrete files or directories.
2. Identify shared interfaces, generated files, migrations and dependency edges.
3. Assign one writer per file; designate the parent as owner of shared integration files.
4. Freeze interface contracts before parallel implementation; serialize dependent tasks.
5. Use isolated worktrees if supported; otherwise parallelize only disjoint writes or read-only tasks.
6. Collect each agent's diff, tests and interface changes; inspect overlap before merging.
7. Merge prerequisites first, then consumers, then shared integration changes; run integration checks.

## Prevent the default mistake
Never assume separate agents imply separate filesystems; do not merge overlapping changes blindly or let agents edit shared lockfiles concurrently.

## Proof
Ownership map, dependency order, diffs, merge results and integration test output.

## Stop and report
Stop when all deliverables integrate or a dependency/conflict blocks progress; report incomplete tasks and conflicts.

## Ownership and integration
- Record each task as owner, allowed paths, forbidden shared paths, prerequisites and output contract.
- Assign schema, public interfaces and lockfiles to a single integration owner.
- If a worker needs a file outside its scope, pause that change and ask the parent to reassign ownership.
- On merge conflict, inspect both changes and rerun affected tests; never discard another worker's work blindly.
