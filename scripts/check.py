"""Validate KISS configuration without third-party dependencies."""
from pathlib import Path
import re
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = {"Read", "Grep", "Glob", "Bash", "Edit", "Write"}

def fields(path):
    parts = path.read_text(encoding="utf-8").split("---", 2)
    if len(parts) != 3 or parts[0].strip():
        raise ValueError(f"{path}: missing frontmatter")
    return dict(line.split(": ", 1) for line in parts[1].splitlines() if ": " in line)

def validate(root):
    errors = []
    agents = {}
    for path in sorted((root / ".claude/agents").glob("*.md")):
        try:
            f = fields(path)
            name = path.stem
            tools = {x.strip() for x in f.get("tools", "").split(",")}
            if f.get("name") != name or not f.get("description"):
                errors.append(f"{path}: invalid name or description")
            if not tools <= ALLOWED or not {"Read", "Grep", "Glob"} <= tools:
                errors.append(f"{path}: invalid tool allowlist")
            if name != "implementation-agent" and tools & {"Edit", "Write"}:
                errors.append(f"{path}: unexpected write tools")
            agents[name] = tools
        except ValueError as exc:
            errors.append(str(exc))
    skills = sorted((root / ".claude/skills").glob("*/SKILL.md"))
    for path in skills:
        try:
            f = fields(path)
            body = path.read_text(encoding="utf-8")
            if f.get("name") != path.parent.name or not f.get("description"):
                errors.append(f"{path}: invalid name or description")
            if not any(f"`{name}`" in body for name in agents):
                errors.append(f"{path}: no explicit agent reference")
            for heading in ("Prerequisites", "Procedure", "Proof", "Stop and report"):
                if not re.search(r"^## " + re.escape(heading), body, re.M | re.I):
                    errors.append(f"{path}: missing {heading}")
        except ValueError as exc:
            errors.append(str(exc))
    if not agents or not skills:
        errors.append("No agents or skills found")
    try:
        json.loads((root / ".claude/settings.json").read_text())
    except (ValueError, OSError) as exc:
        errors.append(str(exc))
    return errors, len(agents), len(skills)

if __name__ == "__main__":
    errors, agents, skills = validate(ROOT)
    for error in errors:
        print(error, file=sys.stderr)
    print(f"{agents} agents, {skills} skills, {len(errors)} configuration errors")
    sys.exit(bool(errors))
