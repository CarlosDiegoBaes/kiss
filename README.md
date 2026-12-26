# kiss

*keep it simple stupid.*

engineering should be hard for the agent and simple for us.

i don't think people should have to become experts in prompt engineering, context management, or agent orchestration just to build something good. the agent should be able to handle that on its own.

kiss is my personal collection of claude code skills, subagents, engineering principles, and adaptive swarm workflows. the idea is to keep the complexity behind the scenes so people can focus on what they actually want to build.

## philosophy

ai should make things simpler for the people using it.

kiss doesn't force every task through the same engineering process. simple problems should have simple solutions, while harder problems deserve more research, independent review, and thorough testing. the agent should know when each is necessary.

the goal is to produce work that has been properly verified, requires less human intervention, avoids unnecessary agent calls, and doesn't repeat the same mistakes.

adding more to the framework doesn't necessarily make it better.

read the [seven beliefs](BELIEFS.md).

## getting started

Clone this repository and run Claude Code from its root:

```sh
git clone https://github.com/CarlosDiegoBaes/kiss.git
cd kiss
claude
```

Try `/kiss` followed by your task. For an existing project, review and copy the desired .claude/ files, BELIEFS.md and orchestration/README.md, and merge CLAUDE.md rather than overwriting your configuration. Restart Claude Code if needed to discover new agents.

## what's inside

- 14 subagents organized around ways of thinking, not departments.
- 10 skills for adaptive collaboration, verification and learning (including the optional Unslop entry point).
- [beliefs](BELIEFS.md) and [orchestration](orchestration/README.md).
- [evaluation plan](evaluations/README.md).

This is an experimental, instruction-driven configuration with an optional deterministic command evidence runner, not a standalone runtime. Actual concurrency, isolation and tool access depend on your Claude Code environment. No performance improvements are claimed yet.

## unslop (experimental)

One optional command, seven explicit modes. Give KISS the rough idea instead of trying to engineer the perfect prompt. Try this experiment with `git clone -b experiment/unslop https://github.com/CarlosDiegoBaes/kiss.git` instead of the default branch.

| Command | Outcome |
| --- | --- |
| `/unslop` | Select the smallest workflow for the task. |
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

For planning, see the [Project Setter diagram references](.claude/skills/unslop/references/diagrams/README.md), adapted from Professor Ahn Nuzen's CSIS-252 project design materials. Use only the templates relevant to the task; KISS still produces its own project-specific Mermaid blueprint.

Review the actual blueprint and diagrams in `.kiss/blueprint/`, then authorize the reviewed scope with `/unslop build`. A fresh plan is a draft, not permission to implement or deploy. Explicit `think` requests actual independent agents and a bounded debate, not invented multi-agent results.

The original skills and agents remain unchanged; `/kiss` still handles ordinary work. Unslop loads one mode guide at a time, using the existing workflows. Its optional standard-library fingerprint helper detects changes to approved documents, not semantic correctness or authenticated user approval. See the [command router](.claude/skills/unslop/SKILL.md), [blueprint contract](.claude/skills/unslop/BLUEPRINT.md) and [evaluation plan and example](experiments/unslop/README.md). The command follows [Claude Code's skill argument and invocation model](https://code.claude.com/docs/en/skills).

## local lesson retrieval (experimental)

For substantial work, KISS can look up relevant lessons rather than load the whole notebook. Verified corrections can be recorded in local, checkout-scoped storage; deliberately approved general lessons can follow the user across projects. The included public lessons are shipped with KISS. No API key, embedding model, external database or automatic upload is needed. [How it works and how to disable or delete notes](.claude/skills/learn-from-failure/MEMORY.md). This is instruction-driven retrieval, not fine-tuning or a guarantee of improved outcomes.

## anti-shortcut engineering

KISS includes targeted workflows for root-cause fixes, runtime verification, test challenges, impact tracing and enforceable lessons. Inspired by [pstack](https://github.com/cursor/plugins/tree/main/pstack); these are independently written KISS instructions, not a bundled copy. See [code standards](CLAUDE.md#code-standards), [the completion gate](.claude/skills/verify-everything/SKILL.md) and the optional [verification runner](.claude/skills/verify-everything/RUNNER.md). The runner records executable evidence, not semantic correctness or automatic deployment. Runtime enforcement of Claude Code behavior is not guaranteed.

## contributing

Question the assumptions. Include reproducible examples and evidence with changes. Never commit credentials or private project context.

KISS code and original documentation are MIT licensed. The diagram reference images have a [separate attribution and rights note](.claude/skills/unslop/references/diagrams/README.md#attribution-and-scope).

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
