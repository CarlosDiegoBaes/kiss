# kiss

*keep it simple stupid.*

engineering should be hard for the agent and simple for us.

i don't think people should have to become experts in prompt engineering, context management, or agent orchestration just to build something good. the agent should be able to handle that on its own.

kiss is my personal collection of claude code skills, subagents, engineering principles, and adaptive swarm workflows. the idea is to keep the complexity behind the scenes so people can focus on what they actually want to build.

## philosophy

ai should make things simpler for the people using it.

kiss doesn't force every task through the same engineering process. simple problems should have simple solutions, while harder problems deserve more research, independent review, and thorough testing. the agent should know when each is necessary.

the goal is a better product, not a cheaper conversation. kiss should deliver complete, thoughtful, reliable work with a simple experience for the human and a maintainable implementation. if more thinking, agents, prototypes or revisions produce better work, use them. passing the tests is the floor, not the ceiling.

time, tokens and agent calls are measurements, not the objective. real user constraints still apply. adding more process, features or complexity to the product without improving it doesn't make it better.

read the [seven beliefs](BELIEFS.md).

## getting started

Clone this repository and run Claude Code from its root:

```sh
git clone https://github.com/CarlosDiegoBaes/kiss.git
cd kiss
claude
```

Try `/kiss` followed by your task. For an existing project, review and copy the desired .claude/ files, BELIEFS.md and orchestration/README.md, and merge CLAUDE.md rather than overwriting your configuration. Restart Claude Code if needed to discover new agents.

## integrated kiss (experimental)

one objective, one controller, one evolving record of evidence. give the agent the destination and a way to measure success; don't tell a frontier model how to think. research, planning, creative exploration, building, checking and learning are capabilities the same agent can combine when they help. they aren't seven stages you need to invoke yourself.

Try the integrated experiment on `experiment/integrated-kiss`, based on `experiment/production-engineering`:

```sh
git clone -b experiment/integrated-kiss https://github.com/CarlosDiegoBaes/kiss.git
cd kiss
claude
```

Start with `/kiss` followed by an outcome, constraints, and a test or score if you have one. The user-selected model remains the lead. On a supported Claude Code version, KISS can select available subagent models and effort for genuinely useful independent assignments, use native workflows when justified and authorized, and fall back to single-agent work. No forced model switch, extra API key, always-on swarm or custom runtime. For a current Claude model/effort playbook and the evidence behind the changes, read the [frontier model research and evaluation plan](experiments/integrated-kiss/README.md). The recommendations are hypotheses pending matched live trials, not guaranteed gains.

## quality-first experiment

The [quality-first branch](https://github.com/CarlosDiegoBaes/kiss/tree/experiment/quality-first) corrects the objective: product quality takes precedence over model efficiency. It removes fixed internal agent and repair-round ceilings, strengthens real product inspection and evaluates complete products beyond functional checks. Existing experimental revisions remain available unchanged. See the [product benchmark](experiments/quality-first/README.md).

## prompt-to-product experiment

KISS should turn an outcome into the intended usable product, not default to a local web scaffold. [Product delivery](.claude/skills/kiss/PRODUCT.md) connects environment discovery, authorized tool installation, native runtime inspection, creative refinement and actual delivery. The [cross-medium experiment](experiments/prompt-to-product/README.md) compares finished apps and playable games against plain Claude. Time and token usage are not quality criteria. Tool installation uses authorized native tools; the included inventory does not install anything or claim working connectivity.

## what's inside

- 14 subagents organized around ways of thinking, not departments.
- 10 skills for adaptive collaboration, verification and learning (including the optional Unslop entry point).
- [beliefs](BELIEFS.md) and [orchestration](orchestration/README.md).
- [evaluation plan](evaluations/README.md).

This is an experimental, instruction-driven configuration with an optional deterministic command evidence runner, not a standalone runtime. Actual concurrency, isolation and tool access depend on your Claude Code environment. No performance improvements are claimed yet.

## unslop (experimental)

One optional command, seven explicit modes. Mode-less `/unslop` now uses the same whole-objective controller as `/kiss`; choose an explicit mode only when you want that bounded deliverable. The original `experiment/unslop` branch preserves the earlier routing implementation.

| Command | Outcome |
| --- | --- |
| `/unslop` | Use the same adaptive controller as `/kiss`; complete the authorized objective. |
| `/unslop plan` | Create engineering scope, architecture, Mermaid drawings, decisions and acceptance checks. |
| `/unslop think` | Independently propose competing ideas, debate them against evidence and adjudicate. |
| `/unslop build` | Implement and verify an approved blueprint without silently changing it. |
| `/unslop eval` | Independent read-only evaluation of the candidate against the original contract. |
| `/unslop fix` | Reproduce a defect, repair its cause and prove the regression. |
| `/unslop simplify` | Eliminate unnecessary complexity while preserving required behavior. |
| `/unslop learn` | Record an evidenced reusable correction into scoped memory. |

Example commands:

```text
/unslop rename the status label to queued
/unslop plan create a local job status dashboard with retry and recovery
/unslop think compare SQLite-backed jobs against an external queue for this project
/unslop build implement R1-R3 from the approved blueprint
/unslop eval inspect the current changes against R1-R5
/unslop fix retrying a failed job can accidentally create a duplicate
/unslop simplify remove duplicate job state handling without changing the API
/unslop learn capture the verified duplicate-job regression lesson
```

Review the actual blueprint and diagrams in `.kiss/blueprint/`, then authorize the reviewed scope with `/unslop build`. A fresh plan is a draft, not permission to implement or deploy. Explicit `think` requests actual independent agents and a bounded debate, not invented multi-agent results.

The existing skills and agents remain available. Explicit Unslop modes load one mode guide; the adaptive controller loads only the capabilities it needs. Its optional standard-library fingerprint helper detects changes to approved documents, not semantic correctness, retention of their original text or authenticated user approval. See the [command router](.claude/skills/unslop/SKILL.md), [blueprint contract](.claude/skills/unslop/BLUEPRINT.md) and [evaluation plan and example](experiments/unslop/README.md). The command follows [Claude Code's skill argument and invocation model](https://code.claude.com/docs/en/skills).

## production engineering (experimental)

using Docker or Kubernetes doesn't make something production-ready. actual engineering means making the right trade-offs and proving the system behaves under its real constraints.

KISS uses nine [engineering dimensions](.claude/skills/verify-everything/PRODUCTION.md): architecture, security, recovery, data integrity, concurrency, observability, maintainability, cost and verifiable correctness. Ordinary changes get focused checks; consequential work gets a risk-driven assessment and evidence, not nine additional skills or a mandatory technology stack. `/unslop plan` incorporates the relevant constraints before construction, `/unslop think` challenges material decisions, `/unslop build` verifies the implementation against its approved contract, and `/unslop eval` challenges what was actually delivered. Unverified readiness stays unknown. This is guidance for the agent, not automatic enforcement or evidence that a deployment is safe.

## local lesson retrieval (experimental)

For substantial work, KISS can look up relevant lessons rather than load the whole notebook. Verified corrections can be recorded in local, checkout-scoped storage; deliberately approved general lessons can follow the user across projects. The included public lessons are shipped with KISS. No API key, embedding model, external database or automatic upload is needed. [How it works and how to disable or delete notes](.claude/skills/learn-from-failure/MEMORY.md). This is instruction-driven retrieval, not fine-tuning or a guarantee of improved outcomes.

## anti-shortcut engineering

KISS includes targeted workflows for root-cause fixes, runtime verification, test challenges, impact tracing and enforceable lessons. Inspired by [pstack](https://github.com/cursor/plugins/tree/main/pstack); these are independently written KISS instructions, not a bundled copy. See [code standards](CLAUDE.md#code-standards), [the completion gate](.claude/skills/verify-everything/SKILL.md) and the optional [verification runner](.claude/skills/verify-everything/RUNNER.md). The runner records executable evidence, not semantic correctness or automatic deployment. Runtime enforcement of Claude Code behavior is not guaranteed.

## contributing

Question the assumptions. Include reproducible examples and evidence with changes. Never commit credentials or private project context.

MIT licensed.

## check it

Use Python 3.12 and run these from the repository root:

```sh
python -m pip install -r requirements-dev.txt
python -m ruff check scripts tests .claude/skills
python -m ruff format --check scripts tests .claude/skills
python -m mypy
python scripts/check.py
python -m unittest discover -s tests
```

CI runs these checks on Linux and Windows. Ruff and strict mypy check KISS-owned Python; the historical experiment fixtures and evidence are intentionally left unchanged. The optional verification runner itself uses only the Python standard library. These checks validate the configuration and runner, including the existing comment/docstring policy, but do not verify all slop or model behavior in arbitrary projects. See [evaluations](evaluations/README.md) for the runtime comparison protocol.
