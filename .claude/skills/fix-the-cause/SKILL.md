---
name: fix-the-cause
description: "Use for defects, repeated failures or workarounds; skip unrelated refactoring."
---

# fix-the-cause

## Prerequisites
Failing example, expected behavior, logs and attempt history.

## Procedure
1. Reproduce expected versus actual behavior before editing. Identify the entry point, failing invariant and environment; record a discriminating regression test when feasible.
2. Trace state and test competing causes; use `root-cause-investigator` if independent investigation would resolve material uncertainty. Reject hypotheses with evidence.
3. After two failed attempts sharing a premise, challenge that premise with a discriminating test.
4. Trace affected callers, shared state, compatibility and recovery risks; identify why workarounds exist.
5. Implement the confirmed root-cause fix and regression test directly or assign `implementation-agent` if delegation is justified.
6. Show the regression fails without the fix and passes with it where safely feasible; rerun affected consumer/regression checks. Remove obsolete workaround only after replacement passes.

## Prevent the default mistake
Do not mask symptoms with retries or suppressed errors; do not delete necessary compatibility.

## Proof
Causal trace, failing then passing regression and diff.

## Stop and report
Stop at verified fix or budget limit; report unknowns.
