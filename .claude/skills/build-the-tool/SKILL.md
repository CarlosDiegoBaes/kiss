---
name: build-the-tool
description: "Repeated manual checks or transformations with stable inputs; skip one-off or unstable workflows."
---

# build-the-tool

## Prerequisites
Repeated examples, expected outputs and constraints.

## Agent selection
For delegated work, start `implementation-agent` as applicable; skip delegation when direct execution suffices.

## Procedure
1. Identify the repeated operation and failure cost.
2. Check for existing tooling before creating new code.
3. Define inputs, outputs and failure behavior.
4. Implement the smallest reusable tool.
5. Test normal, invalid and boundary inputs.
6. Document invocation and limitations.

## Prevent the default mistake
Do not build a framework for a one-off task or automate an unsafe operation without safeguards.

## Proof
Runnable tool, example invocation and test output.

## Stop and report
Stop when reuse is demonstrated or cost outweighs benefit.
