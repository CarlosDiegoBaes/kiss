# kiss

*keep it simple stupid.*

engineering should be hard for the agent, not the human.

i don't think people should need to become experts in prompt engineering, context management, or agent orchestration just to build something good. that's work the agent should be doing.

kiss is my personal collection of claude code skills, subagents, engineering principles, and adaptive swarm workflows. the complexity lives underneath. the human should only need to explain what they want.

## philosophy

intelligence should absorb complexity, not redistribute it to the human.

kiss is not a mandatory engineering pipeline. it chooses how much thinking, building and challenging a problem deserves. simple work stays simple; difficult work gets independent reasoning and evidence. the human owns the destination, not the orchestration.

success is measured by verified outcomes, fewer avoidable human interventions, fewer unnecessary agent calls, and fewer recurring mistakes — not by the size of the framework.

read the [seven beliefs](BELIEFS.md).

## getting started

Clone this repository and run Claude Code from its root:

```sh
git clone https://github.com/CarlosDiegoBaes/kiss.git
cd kiss
claude
```

Try `/kiss` followed by your task. For an existing project, review and copy the desired .claude/ files and merge CLAUDE.md rather than overwriting your configuration. Restart Claude Code if needed to discover new agents.

## what's inside

- 17 subagents organized around ways of thinking, not departments.
- 21 skills for adaptive collaboration, verification and learning.
- [beliefs](BELIEFS.md) and [orchestration](orchestration/README.md).
- [evaluation plan](evaluations/README.md).

This is an experimental, instruction-driven configuration, not a standalone runtime. Actual concurrency, isolation and tool access depend on your Claude Code environment. No performance improvements are claimed yet.

## anti-shortcut engineering

KISS includes targeted workflows for root-cause fixes, runtime verification, test challenges, impact tracing and enforceable lessons. Inspired by the engineering-discipline ideas in [pstack](https://github.com/cursor/plugins/tree/main/pstack); these are independently written KISS instructions, not a bundled copy. Automated enforcement is a future direction, not an existing guarantee.

## contributing

Question the assumptions. Include reproducible examples and evidence with changes. Never commit credentials or private project context.

MIT licensed.

## check it

Run `python3 scripts/check.py` and `python3 -m unittest discover -s tests` from the repository root. CI runs both on pushes and pull requests. These checks validate configuration, not model behavior. See [evaluations](evaluations/README.md) for the runtime comparison protocol.
