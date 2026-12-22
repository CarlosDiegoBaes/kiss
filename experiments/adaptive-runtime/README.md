# Adaptive runtime: measured search, not more instructions

**Status:** opt-in pilot. No startup integration, agents, skills, hooks or stable behavior changed. No live model results yet.

## Why

On December 22, the maintainer supplied a matched Opus 5.6 medium-effort bug-fix trial (three runs per condition). All nine runs passed all 21 hidden checks.

| Condition | List-price cost | Wall time | Hidden checks |
| --- | ---: | ---: | ---: |
| Plain Claude | $0.62 | 149 s | 21/21 |
| Unslop `f51c7a1` | $0.77 | 188 s | 21/21 |
| Integrated KISS `69fe15c` | $0.77 | 179 s | 21/21 |

No KISS run opened the production, verification, beliefs or orchestration guides or used subagents; the lesson search returned nothing. These are maintainer-reported aggregates, not locally reproduced traces. The ceiling effect makes a correctness advantage unobservable on this task. The extra cost is real in those runs.

The new hypothesis is narrower: an **external, budget-aware search controller** can select the next useful experiment using measured results rather than relying on more instructions. A valid solution does not necessarily have to be a better solution.

## Research

- [HarnessTax (Dec 3)](https://huggingface.co/papers/2612.05657): production harness changes frequently alter cost more than accuracy. Minimize unproductive overhead.
- [Rethinking Verification (Oct 25)](https://huggingface.co/papers/2610.34577): independent criticism and revision can improve some tasks; fixed gates can be costly. Start with an independent deterministic scorer when one exists.
- [NVIDIA Mid-Harness](https://research.nvidia.com/publication/2026-12_mid-harness-scaling-actions-between-model-and-harness-terminal-agents): selective candidate action generation is promising when the verifier is capable. This pilot operates at *whole candidate* boundaries, not inside model tool calls.
- [SWE-Verifier](https://huggingface.co/papers/2610.30284): selective intervention may be more efficient than checking every step.
- [Microsoft TokenEconomizer](https://huggingface.co/papers/2610.22732): observations can help target reusable micro-skills and reduce repeated failure loops. Persistent experience learning is future work, not implemented here.
- [NVIDIA Nanolize](https://huggingface.co/papers/2612.10354): keep behavior checks separate from changes.
- [Hugging Face agentic evaluation guide](https://huggingface.co/blog/agentic-evals): validate graders against known-good and shortcut behavior and share versioned traces with limitations.

These papers studied different models and settings; none demonstrates a win for KISS on Opus 5.6.

## First controlled task

A deterministic seeded instance contains 24 jobs and four heterogeneous machines. Job processing time depends on machine, release, due date, family and weight. The model can use any method to propose four ordered lists of jobs. The evaluator requires each job exactly once, computes actual completion times and penalizes weighted tardiness, makespan and changeovers. Smaller objective is better. It never executes model-generated code or accepts a model-reported score.

There is a valid due-date greedy baseline, and a non-model local-search reference with the same objective. The reference is not an optimality proof, and is not given to model candidates. The seed and entire job instance are visible; this is an instance optimization problem, not a hidden-test demonstration of a general solver. Report results across fresh seeds reserved before tuning. Even if adaptive beats plain, a much better cheap algorithmic reference may make using a model for this particular task unjustified.

| Condition | Behavior |
| --- | --- |
| plain | One fresh Claude Code invocation with the full estimated budget, original task and valid baseline. |
| restarts | Independent invocations with the same prompt and smaller slices of that budget; deterministically keep the best valid candidate. |
| adaptive | Start the same way. After invalid output, send the measured validation failure. After improvement, share the incumbent and component scores. On a stall, seek a different solution; retain only strict improvements. Stop after two consecutive non-improvements. |

All conditions use the same model, effort, generated instance, starting schedule, JSON schema, grader and wall-time ceiling. Restarts isolate the effect of feedback from simply sampling more answers. The number of calls and budget spending may differ, which are measured outcomes. Another useful control is plain with higher effort at the same maximum budget.

This is a small **data-only** benchmark for test-time selection, not a replacement for native Claude Code. Built-in tools and MCP are disabled consistently for every arm; safe mode suppresses ordinary customizations while keeping normal authentication and permissions. Managed configuration can remain active. The result does not establish performance in a Bash-enabled repository or a full coding task. Do not claim that we implemented a shell-action interceptor, uncertainty classifier, self-evolving memory or provider router. Those would need a subsequent independently evaluated experiment. No permission policies are bypassed.

## Run locally

Python 3.12, no dependencies for the experiment. From the repository root:

```sh
python -m unittest discover -s experiments/adaptive-runtime -v
python experiments/adaptive-runtime/run.py --demo --condition adaptive --output ../kiss-runtime-demo
```

The demo is deterministic local search, not a model. It exercises scoring, acceptance, branching and stopping at zero estimated model cost. The default seed (`20261222`) scores 2917 with greedy and 826 with the demo's 1000-move search. The 5000-move reference scores 556.

Install and authenticate current Claude Code separately. The latest [CLI reference](https://code.claude.com/docs/en/cli-reference) and [structured output docs](https://code.claude.com/docs/en/headless) describe the flags in the adapter. We use normal authenticated print mode (not `--bare`), with a fresh temporary directory, native structured output, explicit model/effort, no regular tools, no MCP config, no session persistence and no browser. Synthetic problem data is sent to Anthropic when `--live` is selected. Verify effective provider, model and policy with a disposable setup first; no private projects or tokens should be included. This is not a sandbox or security boundary.

Each command below explicitly opts into model calls, with a nominal estimated budget of $1.00 and a 300-second wall-time limit for the condition. Direct CLI model limits are estimates and may overshoot; this is not a billing cap. Subscription limits can still apply. Use new output paths each time.

```powershell
python experiments/adaptive-runtime/run.py --live --condition plain --seed 20261222 --budget 1.00 --output ../kiss-runtime-plain
python experiments/adaptive-runtime/run.py --live --condition restarts --seed 20261222 --budget 1.00 --output ../kiss-runtime-restarts
python experiments/adaptive-runtime/run.py --live --condition adaptive --seed 20261222 --budget 1.00 --output ../kiss-runtime-adaptive
python experiments/adaptive-runtime/run.py --live --condition plain --effort high --seed 20261222 --budget 1.00 --output ../kiss-runtime-plain-high
```

The four commands above have a combined nominal $4 list-price allowance, not a guarantee. Test one seed to check compatibility before authorizing more runs. For the matched study, predeclare at least five fresh seeds and alternate order. Repeat each seed/condition if variance is substantial. Preserve failed and invalid attempts. Keep limits, tools and model identical unless explicitly testing effort. Never count demo runs as model evidence.

The runner launches a new CLI session per call, divides the remaining estimated budget across remaining planned attempts, records each invocation and stops on unknown spend or CLI failure instead of starting another. It does not silently switch models or ask Claude to approve its own results. It cannot guarantee actual spend from another process or an interrupted CLI. Check raw responses for actual per-model usage and flag model fallbacks or missing model evidence.

## Receipts and judgments

Each new output directory contains the fixed instance and baseline, configuration, the best valid schedule retained, a final summary, and per-attempt prompt, raw CLI response (when available), measured score or validation failure, cost estimate, elapsed time, decision mode and acceptance decision. A baseline fallback is distinguished from the best submitted model schedule (`best_model_objective` is null when no model candidate was valid). With the demo, that field describes the simulated candidate, not a model.

Score absolute objective and percentage improvement over the same baseline. Compare actual estimated spend, duration, invalid rate, attempts and best candidate, with model/version evidence. Treat incomplete cost, unsupported CLI, mismatched effective model, or model error as an incomplete run, not a successful zero-cost solution. Independently rescore the saved schedule using the immutable evaluator. Report both feedback-vs-restarts quality and quality at comparable spend; do not claim an improvement solely because one arm got more calls.

Promote nothing off this experiment until results support it. If feedback cannot beat independent restarts or full-budget plain on fresh instances, discard or simplify the controller. If it wins, the next test should allow native code tools in a separately isolated engineering task and use protected acceptance tests plus a real performance score; then evaluate selective independent code review and measured stall detection. The current experiment intentionally does not change the existing skill routing or simulate tool-call interception.
