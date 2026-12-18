---
name: fix-the-cause
description: "Use for defects, repeated failures or workarounds; skip unrelated refactoring."
---

# fix-the-cause

## Prerequisites
Failing example, expected behavior, logs and attempt history.

## Procedure
1. Reproduce before editing.
2. Start `root-cause-investigator` to trace state and test competing causes.
3. After two failed attempts sharing a premise, challenge that premise with a discriminating test.
4. Identify why workarounds exist and preserve necessary compatibility.
5. Assign `implementation-agent` the confirmed root-cause fix and regression test.
6. Rerun reproduction and regressions; remove obsolete workaround only after replacement passes.

## Prevent the default mistake
Do not mask symptoms with retries or suppressed errors; do not delete necessary compatibility.

## Proof
Causal trace, failing then passing regression and diff.

## Stop and report
Stop at verified fix or budget limit; report unknowns.
