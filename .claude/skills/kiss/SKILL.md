---
name: kiss
description: "Choose the smallest effective engineering workflow for the task."
---
# kiss

## Prerequisites
User objective, repository context and authorized scope.

## Procedure
1. For local, understood work, fix it directly and run focused checks.
2. For substantial work, establish the [acceptance contract](../../../orchestration/README.md#acceptance-contract) before editing. For uncertain work, reproduce the problem and define observable success. Use a targeted skill only for a specific gap; ask `intent-reader` only when missing intent prevents a safe decision.
3. Check actual behavior, including affected failure paths. Repair failures and repeat the checks; use [verify-everything](../verify-everything/SKILL.md) when the evidence is incomplete or the work is consequential.
4. For consequential work or delegation, follow [orchestration](../../../orchestration/README.md).

## Prevent the default mistake
Do not swarm or repeat work without a concrete benefit.

## Proof
Observed results against the original requirements.

## Stop and report
Report results and genuine blockers. Do not turn a simple task into a pipeline.
