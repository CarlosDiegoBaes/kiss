---
name: prove-it-runs
description: "Runnable features and integrations; skip documentation-only changes."
---

# prove-it-runs

## Prerequisites
Run instructions, authorized environment and acceptance criteria.

## Procedure
1. Identify the actual entry point and dependencies.
2. Start the application or invoke the real interface.
3. Exercise a representative successful flow.
4. Exercise a relevant failure flow.
5. Inspect outputs and persisted state where applicable.
6. Record environment and any unavailable dependencies.

## Prevent the default mistake
Compilation, screenshots alone and mocked responses are not proof of live integration.

## Proof
Commands, exit codes, observed responses and state checks with secrets redacted.

## Stop and report
Stop after representative flows or an environment blocker; distinguish live, mocked and untested.
