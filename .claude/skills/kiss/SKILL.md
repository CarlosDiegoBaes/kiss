---
name: kiss
description: "Route a natural-language engineering task; skip orchestration for trivial questions or edits."
---

# kiss

## Prerequisites
User objective, repository context if applicable, and permission boundaries.

## Procedure
1. Inspect relevant files and identify acceptance criteria; ask only blocking questions.
2. Classify as small only if scope is clear, changes are localized, dependencies are understood and risk is low.
3. For small tasks, execute directly and run a targeted check.
4. For uncertainty use parallel-think; for independent work use divide-and-solve; for missing capability use find-missing-expertise.
5. For implementation with meaningful failure risk use build-break-fix; for consequential changes add blind-review.
6. Delegate through the parent with explicit contracts; default to three concurrent agents and two repair rounds.
7. Integrate results and run verify-everything against acceptance criteria.

## Prevent the default mistake
Never launch a swarm merely because the request sounds ambitious; never classify a security-sensitive change as small solely by line count.

## Proof
Routing rationale, changed paths, actual test output or file references.

## Stop and report
Stop on verified acceptance or a blocker/budget limit; report outcome, evidence, assumptions and remaining risks.

## Routing boundaries
- A small change must have a known verification method; uncertainty about behavior moves it out of the direct route.
- For conflicting proposals use compete-and-merge; for uncertain consensus use challenge-consensus.
- For risky design before edits use simulate-before-build; for a failed delegation use recover-failed-agent.
- If the requested action exceeds permissions, stop and ask rather than recruiting around the restriction.

## Anti-shortcut routing
- For substantial implementation apply no-shortcuts and finish-the-job.
- For defects use fix-the-cause; after repeated failures use rethink-the-problem.
- For runnable features use prove-it-runs; for critical tests use test-the-test.
- For shared changes use trace-the-impact; for repeated mistakes use enforce-the-lesson.
