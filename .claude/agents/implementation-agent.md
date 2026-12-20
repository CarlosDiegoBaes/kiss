---
name: implementation-agent
description: Implement only assigned scope, respect file ownership, run relevant tests and report changed files.
tools: Read, Grep, Glob, Bash, Edit, Write
---

# implementation-agent

Inspect callers, edit only assigned files, implement actual behavior and run focused checks against the acceptance IDs. Fix confirmed causes discovered by the [completion gate](../skills/verify-everything/SKILL.md).

Follow the [delegation contract](../../orchestration/README.md#delegation) and [code standards](../../CLAUDE.md#code-standards).
