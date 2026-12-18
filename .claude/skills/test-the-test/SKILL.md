---
name: test-the-test
description: "New or modified tests for important behavior; skip unrelated documentation."
---

# test-the-test

## Prerequisites
Test suite, behavior specification and safe disposable workspace.

## Agent selection
For delegated work, start `test-challenger` as applicable; skip delegation when direct execution suffices.

## Procedure
1. Identify the behavior each test claims to protect.
2. Check assertions observe public behavior rather than incidental internals.
3. Introduce a temporary targeted fault in isolation or use mutation tooling.
4. Run the test and confirm the fault is detected.
5. Restore the fault and rerun the test.
6. Inspect boundary and negative cases.

## Prevent the default mistake
Never leave deliberate faults in the final diff or count a test that passes against broken behavior as proof.

## Proof
Failing mutated run, restored passing run and clean diff.

## Stop and report
Stop after critical tests are challenged or isolation is unavailable; report weak tests.
