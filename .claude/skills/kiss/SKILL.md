---
name: kiss
description: "Route engineering tasks; skip orchestration for trivial questions or localized low-risk edits."
---
# kiss

## Prerequisites
User objective, repository context and permissions.

## Procedure
1. Inspect existing behavior and actual constraints. For substantial work, establish the single acceptance contract in orchestration/README.md. Start `intent-reader` only for consequential ambiguity.
2. Select direct, substantial or consequential effort by risk and uncertainty. Execute directly when scope is localized, risk low, dependencies understood and verification known.
3. Start `team-builder` only if complex routing is unclear. Choose one primary workflow: fix-the-cause for defects, parallel-think for uncertain decisions, divide-and-solve for independent work, build-break-fix for risky implementation.
4. Define observable success and failure oracles before changing behavior. Reuse acceptance IDs across tasks; compare alternatives and investigate real failure modes for consequential choices.
5. Add at most one targeted supplementary skill for uncovered risk.
6. Run verify-everything as a single repair loop for substantial work; reuse only evidence valid for the final integrated candidate. If build-break-fix already completed it and the candidate is unchanged, do not repeat.
7. Report complete/partial/blocked, per-requirement evidence, decisions, unknowns and release status. Never confuse local verification with deployed success.

## Routing boundaries
- Use blind-review only if independent review is needed and not already performed.
- Use test-the-test only for critical tests with uncertain adequacy.
- Use trace-the-impact for shared contracts; inspect-the-product for user-facing changes.
- Default to three concurrent agents and three shared evidence-driven repair rounds; ask before expanding.

## Prevent the default mistake
Never swarm for its own sake or repeat a checklist under another skill name. Never skip critical investigation because the request is short. Do not pass unresolved local defects back to the human when a bounded in-scope repair is possible. Never bypass permissions.

## Proof
Routing rationale, changed paths and actual verification evidence.

## Stop and report
Stop at verified acceptance or a real blocker/budget limit; report unknowns.
