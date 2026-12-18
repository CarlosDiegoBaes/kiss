---
name: remove-the-workaround
description: "Temporary patches or suppressed failures that can be replaced safely; skip necessary documented compatibility shims."
---

# remove-the-workaround

## Prerequisites
Workaround, original failure and regression checks.

## Procedure
1. Locate workaround and identify why it exists.
2. Reproduce the underlying problem in isolation.
3. Determine whether the original constraint still applies.
4. Implement a root-cause fix or justified replacement.
5. Remove the workaround only after replacement passes.
6. Run affected regression and compatibility checks.

## Prevent the default mistake
Do not delete a workaround merely because it looks ugly or replace it with another hidden workaround.

## Proof
Original reproduction, replacement diff and regression output.

## Stop and report
Stop when workaround is safely removed or retained with justification.
