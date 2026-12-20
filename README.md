# kiss

*keep it simple stupid.*

# kiss

*keep it simple stupid.*

engineering should be hard for the agent and simple for us.

i don't think people should have to become experts in prompt engineering, context management, or agent orchestration just to build something good. the agent should be able to handle that on its own.

kiss is my personal collection of claude code skills, subagents, engineering principles, and adaptive swarm workflows. the idea is to keep the complexity behind the scenes so people can focus on what they actually want to build.

## philosophy

ai should make things simpler for the people using it.

kiss doesn't force every task through the same engineering process. simple problems should have simple solutions, while harder problems deserve more research, independent review, and thorough testing. the agent should know when each is necessary.

the goal is to produce work that has been properly verified, requires less human intervention, avoids unnecessary agent calls, and doesn't repeat the same mistakes.

## philosophy

kiss doesn't follow a fixed engineering pipeline. it adapts to the problem at hand. simple tasks don't need elaborate workflows, and difficult ones deserve thorough research, independent review, and proper testing. the user decides what to build, and the agent figures out how to build it.

what matters is whether the work has been verified, how often the user needs to step in, how efficiently agents are used, and whether the same mistakes keep happening. adding more to the framework doesn't necessarily make it better.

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

- 17 subagents organized around ways of thinking, not departments.
- 21 skills for adaptive collaboration, verification and learning.
- [beliefs](BELIEFS.md) and [orchestration](orchestration/README.md).
- [evaluation plan](evaluations/README.md).

This is an experimental, instruction-driven configuration with an optional deterministic command evidence runner, not a standalone runtime. Actual concurrency, isolation and tool access depend on your Claude Code environment. No performance improvements are claimed yet.

## anti-shortcut engineering

KISS includes targeted workflows for root-cause fixes, runtime verification, test challenges, impact tracing and enforceable lessons. Inspired by [pstack](https://github.com/cursor/plugins/tree/main/pstack); these are independently written KISS instructions, not a bundled copy. See [code standards](CLAUDE.md#code-standards), [the completion gate](.claude/skills/verify-everything/SKILL.md) and the optional [verification runner](.claude/skills/verify-everything/RUNNER.md). The runner records executable evidence, not semantic correctness or automatic deployment. Runtime enforcement of Claude Code behavior is not guaranteed.

## contributing

Question the assumptions. Include reproducible examples and evidence with changes. Never commit credentials or private project context.

MIT licensed.

## check it

Run `python3 scripts/check.py` and `python3 -m unittest discover -s tests` from the repository root. CI runs both on pushes and pull requests. These checks validate configuration, the local verification runner, and the absence of comments/narrative docstrings in KISS-owned Python source using language-aware parsing. They do not verify all slop or model behavior in arbitrary projects. See [evaluations](evaluations/README.md) for the runtime comparison protocol.
