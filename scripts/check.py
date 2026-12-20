"""Validate KISS configuration without third-party dependencies."""
from pathlib import Path
import re
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = {"Read", "Grep", "Glob", "Bash", "Edit", "Write"}

def fields(path):
    # KISS uses flat, single-line frontmatter; reject ambiguous or duplicate
    # fields rather than silently accepting a partial parse as validation.
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        raise ValueError(f"{path}: missing frontmatter")
    end = lines.index("---", 1)
    result = {}
    for line in lines[1:end]:
        match = re.fullmatch(r"([a-z][a-zA-Z0-9_-]*): (.+)", line)
        if not match:
            raise ValueError(f"{path}: unsupported frontmatter line: {line}")
        key, value = match.groups()
        if key in result:
            raise ValueError(f"{path}: duplicate frontmatter field {key}")
        result[key] = value
    return result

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
    skill_dirs = sorted(path for path in (root / ".claude/skills").glob("*") if path.is_dir())
    skills = [path / "SKILL.md" for path in skill_dirs]
    known_references = set(agents) | {path.name for path in skill_dirs}
    for path in skills:
        if not path.is_file():
            errors.append(f"{path}: missing skill file")
            continue
        try:
            f = fields(path)
            body = path.read_text(encoding="utf-8")
            if f.get("name") != path.parent.name or not f.get("description"):
                errors.append(f"{path}: invalid name or description")
            # Backticked lowercase kebab-case identifiers in SKILL.md name
            # KISS agents or skills. Check all of them, not merely one hit.
            references = set(re.findall(r"`([a-z]+(?:-[a-z]+)+)`", body))
            if not references & agents.keys():
                errors.append(f"{path}: no explicit agent reference")
            for reference in sorted(references - known_references):
                errors.append(f"{path}: unknown agent or skill reference {reference}")
            for heading in ("Prerequisites", "Procedure", "Proof", "Stop and report"):
                if not re.search(r"^## " + re.escape(heading) + r"\s*$", body, re.M | re.I):
                    errors.append(f"{path}: missing {heading}")
        except ValueError as exc:
            errors.append(str(exc))
    if not agents or not skills:
        errors.append("No agents or skills found")
    try:
        settings = json.loads((root / ".claude/settings.json").read_text(encoding="utf-8"))
        if not isinstance(settings, dict):
            errors.append("settings.json must contain a JSON object")
    except (ValueError, OSError) as exc:
        errors.append(str(exc))
    return errors, len(agents), len(skills)

if __name__ == "__main__":
    errors, agents, skills = validate(ROOT)
    for error in errors:
        print(error, file=sys.stderr)
    print(f"{agents} agents, {skills} skills, {len(errors)} configuration errors")
    sys.exit(bool(errors))
