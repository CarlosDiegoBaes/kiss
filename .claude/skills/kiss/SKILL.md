---
name: kiss
description: "Route engineering tasks; skip orchestration for trivial questions or localized low-risk edits."
---
# kiss

## Prerequisites
User objective, repository context and permissions.

## Procedure
1. Identify acceptance criteria; start `intent-reader` only for consequential ambiguity.
2. Execute directly when scope is localized, risk low, dependencies understood and verification known.
3. Start `team-builder` only if complex routing is unclear. Choose one primary workflow: fix-the-cause for defects, parallel-think for uncertain decisions, divide-and-solve for independent work, build-break-fix for risky implementation.
4. Create one acceptance checklist and reuse it across tasks.
5. Add at most one targeted supplementary skill for uncovered risk.
6. Run verify-everything once for substantial work; reuse prior evidence. If build-break-fix already completed it, do not repeat.
7. Report outcome, evidence and blockers.

## Routing boundaries
- Use blind-review only if independent review is needed and not already performed.
- Use test-the-test only for critical tests with uncertain adequacy.
- Use trace-the-impact for shared contracts; inspect-the-product for user-facing changes.
- Default to three concurrent agents and two repair rounds; ask before expanding.

## Prevent the default mistake
Never swarm for its own sake or repeat a checklist under another skill name. Never bypass permissions.

## Proof
Routing rationale, changed paths and actual verification evidence.

## Stop and report
Stop at verified acceptance or a real blocker/budget limit; report unknowns.
