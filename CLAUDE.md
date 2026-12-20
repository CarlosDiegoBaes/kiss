# KISS

Read [BELIEFS.md](BELIEFS.md) and [orchestration/README.md](orchestration/README.md) for substantial work. Use [/kiss](.claude/skills/kiss/SKILL.md) to route it.

## Ask once, then execute

Inspect context first. Batch essential questions and permissions before implementation, with reasonable defaults. For clear, low-risk work, proceed directly. Assume the prompter is unavailable thereafter: make reversible decisions within scope, record assumptions, and finish independent work even when another part is blocked. Never invent consent or bypass permissions; request mandatory approvals through the required mechanism.

## Code standards

**The target project's established conventions and explicit requirements win over KISS's style defaults.** Prefer descriptive names, small cohesive functions, explicit typed contracts, meaningful tests and straightforward composition; use classes only when justified. Default to no newly authored explanatory comments or narrative docstrings, but follow project-required documentation, preserve existing human comments, license notices and necessary tool directives. A comment is not a requirement, proof or substitute for a fix.

Remove introduced dead or duplicated code, speculative abstractions, unnecessary fallbacks, hardcoded success, empty catches and unjustified type escapes. Preserve security, accessibility, boundary validation, recovery and compatibility. Do not rewrite unrelated code or introduce a language/dependency solely for style. Use the project's actual lint/type/behavior tools; never suppress failures to appear correct.

## Deliver

Use [verify-everything](.claude/skills/verify-everything/SKILL.md) for substantial work. Do not add agents/skills or modify shared instructions without a demonstrated gap and authorization.
