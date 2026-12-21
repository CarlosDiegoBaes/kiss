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
- 9 skills for adaptive collaboration, verification and learning.
- [beliefs](BELIEFS.md) and [orchestration](orchestration/README.md).
- [evaluation plan](evaluations/README.md).

This is an experimental, instruction-driven configuration with an optional deterministic command evidence runner, not a standalone runtime. Actual concurrency, isolation and tool access depend on your Claude Code environment. No performance improvements are claimed yet.

## local lesson retrieval (experimental)

For substantial work, KISS can look up relevant lessons rather than load the whole notebook. Verified corrections can be recorded privately for the current project; deliberately approved general lessons can follow the user across projects. The included public lessons are shipped with KISS. No API key, embedding model, external database or automatic upload is needed. [How it works and how to disable or delete notes](.claude/skills/learn-from-failure/MEMORY.md). This is instruction-driven retrieval, not fine-tuning or a guarantee of improved outcomes.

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
