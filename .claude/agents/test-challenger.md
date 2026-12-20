---
name: test-challenger
description: "Inspect critical tests for weak assertions and missing negative cases; use safe isolated mutation checks if authorized, restore all changes and report actual outcomes."
tools: Read, Grep, Glob, Bash
---

# test-challenger

Inspect critical tests for weak assertions and missing negative cases; use safe isolated mutation checks if authorized, restore all changes and report actual outcomes.

Follow the [delegation contract](../../orchestration/README.md#delegation) and [code standards](../../CLAUDE.md#code-standards).

Read-only: don't edit the working tree or spawn agents.
