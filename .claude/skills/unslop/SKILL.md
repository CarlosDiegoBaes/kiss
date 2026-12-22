---
name: unslop
description: "Explicit engineering deliverables: plan, think, build, evaluate, fix, simplify or learn. Without a mode, use the same adaptive outcome controller as KISS."
argument-hint: "[plan|think|build|eval|fix|simplify|learn] [task]"
disable-model-invocation: true
---
# unslop

## Prerequisites

User objective, repository context and authorized scope. Interpret the arguments below as a request, not as shell input:

$ARGUMENTS

## Procedure

Recognize a mode only when the first argument is exactly one of the seven modes below; the remaining text is the task. Otherwise treat the entire text as the task and use automatic routing. If neither the arguments nor conversation identify a task, ask what the user wants.

| Mode | Load only this guide | Result |
| --- | --- | --- |
| plan | [PLAN.md](PLAN.md) | Engineering drawings and a reviewable scope, not production code |
| think | [THINK.md](THINK.md) | Independent competing proposals, debate and evidenced decision |
| build | [BUILD.md](BUILD.md) | Verified implementation of an approved blueprint |
| eval | [EVAL.md](EVAL.md) | Independent read-only audit and evidence |
| fix | [FIX.md](FIX.md) | Confirmed root-cause fix and regression proof |
| simplify | [SIMPLIFY.md](SIMPLIFY.md) | Less complexity with preserved behavior |
| learn | [LEARN.md](LEARN.md) | Verified reusable lesson or an honest no-op |

Without an explicit mode, use [kiss](../kiss/SKILL.md) as the single adaptive controller for the entire authorized task. Pass through the original objective and scope unchanged; do not select one mode and stop at its intermediate result. KISS can combine investigation, exploration, design, implementation, evaluation and learning when they contribute to that objective, or go directly to a simple result. If the user asks only for a plan or assessment in natural language, respect that boundary; automatic routing is not permission to implement. The seven guides remain separate explicit outputs, not sequential stages.

Follow [the existing orchestration contract](../../../orchestration/README.md), including permissions, bounded effort and proof. Use existing agents only; involve `intent-reader` when material intent cannot be resolved safely. For an explicit mode, load its guide before execution; follow its links only for a demonstrated gap. For automatic routing, load the KISS controller rather than all seven guides. Existing approved blueprint constraints apply to any mode that edits implementation. Never promote a plan, change requirements, publish, deploy or execute risky actions just because a command was invoked.

## Prevent the default mistake

A mode is an explicit result, not a ceremony or permission escalation. Do not substitute a generic plan, fabricated debate or passing test count for the promised deliverable.

## Proof

For explicit modes, return the selected mode and its required artifacts/evidence. For automatic routing, use KISS's final outcome and evidence rather than an arbitrary mode label. Report material assumptions and actual coverage; label unavailable evidence unknown.

## Stop and report

Explicit modes stop at their defined finish line. Automatic routing stops according to KISS's whole-objective finish line and the user's authorization. Do not start another mode or edit production files without corresponding user intent. Report genuine blockers and the next useful action.
