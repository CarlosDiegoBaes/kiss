---
name: blind-review
description: "Independent review of consequential changes, substantial product quality, or an explicit /blind-review request."
---
# blind-review

## Prerequisites
Artifact or diff and the user's original requirements. Include existing check commands if available.

## Agent selection
An explicit /blind-review request requires a fresh `quality-judge`. For automatic routing, use independent review when material product-quality opportunities or risks justify it. If independence is unavailable, report that blind review was not performed.

## Procedure
1. Give the reviewer the artifact, scope, original requirements and existing check commands. Do not include author rationale, suspected defects, previous findings or criteria tailored to findings the parent already saw.
2. Let the reviewer inspect independently. Require severity, impact and reproducible or specific code evidence for each finding; separate uncertain claims from confirmed defects.
3. Collect the verdict before discussing it. Reconcile disagreements against actual behavior or source, not agreement between agents.
4. When a repair is authorized, re-review affected behavior and verify the final candidate. Otherwise leave files unchanged.

## Prevent the default mistake
Do not replace requested independent review with a self-review or claim that delegation happened without a reviewer result.

## Proof
Reviewer result, covered scope, evidence and remaining unknowns.

## Stop and report
Report the verdict, coverage and any limits on independence. Do not perform work outside the requested scope.
