---
name: measure-before-claiming
description: "Performance, cost or quality improvement claims; skip changes with no such claim."
---

# measure-before-claiming

## Prerequisites
Metric definition, baseline and reproducible workload.

## Agent selection
For delegated work, start `evidence-checker` as applicable; skip delegation when direct execution suffices.

## Procedure
1. Define metric and success threshold before measurement.
2. Record environment, versions and workload.
3. Measure baseline and candidate under comparable conditions.
4. Repeat enough to expose variability; report sample count.
5. Compare results and identify confounders.
6. Retain raw outputs and qualify conclusions.

## Prevent the default mistake
Do not cherry-pick runs, compare different workloads or claim speedups from intuition.

## Proof
Raw measurements, commands, sample count and comparison.

## Stop and report
Stop at defensible measurement or unavailable baseline; report uncertainty.
