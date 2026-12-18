---
name: trace-the-impact
description: "Changes to shared interfaces, dependencies or state; skip isolated low-risk edits."
---

# trace-the-impact

## Prerequisites
Proposed diff, dependency map and baseline tests.

## Agent selection
For delegated work, start `solution-finder` as applicable; skip delegation when direct execution suffices.

## Procedure
1. Identify changed public contracts and shared resources.
2. Search for callers, consumers and configuration references.
3. Map direct and transitive effects including data migrations.
4. Identify compatibility and rollback risks.
5. Run affected consumer and integration checks.
6. Document untested downstream surfaces.

## Prevent the default mistake
Do not assume a local test proves downstream compatibility.

## Proof
Caller references, impact map and actual regression output.

## Stop and report
Stop when material consumers are checked or unknowns documented.
