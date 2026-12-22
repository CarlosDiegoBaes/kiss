---
name: unslop
description: "Explicit engineering workflows: plan a blueprint, debate ideas, build, evaluate, fix, simplify or learn. Without a mode, choose the smallest useful workflow."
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

For automatic routing, inspect context and select the smallest workflow that advances the user's actual objective: unclear new project -> plan; consequential unresolved decision -> think; approved project implementation -> build; explicit assessment -> eval; observed defect -> fix; excessive complexity -> simplify; evidenced recurring failure -> learn. Clear local or ordinary work uses [kiss](../kiss/SKILL.md) directly. Do not turn automatic routing into seven sequential stages.

Follow [the existing orchestration contract](../../../orchestration/README.md), including permissions, bounded effort and proof. Use existing agents only; involve `intent-reader` when material intent cannot be resolved safely. Load the selected guide before execution; follow its links only for a demonstrated gap. Existing approved blueprint constraints apply to any mode that edits implementation. Never promote a plan, change requirements, publish, deploy or execute risky actions just because a command was invoked.

## Prevent the default mistake

A mode is an explicit result, not a ceremony or permission escalation. Do not substitute a generic plan, fabricated debate or passing test count for the promised deliverable.

## Proof

Return the selected mode, its required artifacts/evidence, material assumptions and actual coverage. Label unavailable evidence unknown.

## Stop and report

Stop at the selected mode's finish line. Do not start another mode or edit production files without corresponding user intent. Report genuine blockers and the next useful action.
