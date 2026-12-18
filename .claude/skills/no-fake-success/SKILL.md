---
name: no-fake-success
description: "Changes to tests, error handling or integrations where success can be simulated; skip pure prose."
---

# no-fake-success

## Prerequisites
Diff, expected behavior and test suite.

## Procedure
1. Inspect success paths for hardcoded responses and unconditional returns.
2. Inspect exception handlers and fallback paths.
3. Check mocks and fixtures are confined to intended test boundaries.
4. Force a dependency failure in an authorized test environment.
5. Confirm failure is observable and success is not reported.
6. Run normal and failure-path checks.

## Prevent the default mistake
Do not remove validation, suppress errors or change assertions to manufacture green results.

## Proof
Diff references and actual positive and negative test output.

## Stop and report
Stop when false-success paths are ruled out or documented; report remaining risks.
