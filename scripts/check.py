import ast
import json
import re
import sys
import tokenize
from io import StringIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = {"Read", "Grep", "Glob", "Bash", "Edit", "Write"}
REVIEWER_SAFETY = "Read-only: don't edit the working tree or spawn agents."


def fields(path: Path) -> dict[str, str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        raise ValueError(f"{path}: missing frontmatter")
    end = lines.index("---", 1)
    result: dict[str, str] = {}
    for line in lines[1:end]:
        match = re.fullmatch(r"([a-z][a-zA-Z0-9_-]*): (.+)", line)
        if not match:
            raise ValueError(f"{path}: unsupported frontmatter line: {line}")
        key, value = match.groups()
        if key in result:
            raise ValueError(f"{path}: duplicate frontmatter field {key}")
        result[key] = value
    return result


def validate(root: Path) -> tuple[list[str], int, int]:
    errors: list[str] = []
    agents: dict[str, set[str]] = {}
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
            if name != "implementation-agent" and "Bash" in tools:
                lines = path.read_text(encoding="utf-8").splitlines()
                if REVIEWER_SAFETY not in lines[lines.index("---", 1) + 1 :]:
                    errors.append(f"{path}: missing inline read-only safety rule")
            agents[name] = tools
        except ValueError as exc:
            errors.append(str(exc))
    skill_dirs = sorted(
        path for path in (root / ".claude/skills").glob("*") if path.is_dir()
    )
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
            references = set(re.findall(r"`([a-z]+(?:-[a-z]+)+)`", body))
            if not references & agents.keys():
                errors.append(f"{path}: no explicit agent reference")
            for reference in sorted(references - known_references):
                errors.append(f"{path}: unknown agent or skill reference {reference}")
            for heading in ("Prerequisites", "Procedure", "Proof", "Stop and report"):
                if not re.search(
                    r"^## " + re.escape(heading) + r"\s*$", body, re.M | re.I
                ):
                    errors.append(f"{path}: missing {heading}")
        except ValueError as exc:
            errors.append(str(exc))
    if not agents or not skills:
        errors.append("No agents or skills found")
    try:
        settings = json.loads(
            (root / ".claude/settings.json").read_text(encoding="utf-8")
        )
        if not isinstance(settings, dict):
            errors.append("settings.json must contain a JSON object")
    except (ValueError, OSError) as exc:
        errors.append(str(exc))
    return errors, len(agents), len(skills)


def source_violations(path: Path) -> list[str]:
    violations: list[str] = []
    try:
        with tokenize.open(path) as file:
            source = file.read()
        tree = ast.parse(source, filename=str(path))
        compile(tree, str(path), "exec")
        for token in tokenize.generate_tokens(StringIO(source).readline):
            if token.type == tokenize.COMMENT:
                violations.append(f"{path}:{token.start[0]}: code comment")
        for node in ast.walk(tree):
            if isinstance(
                node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
            ):
                if ast.get_docstring(node, clean=False) is not None:
                    violations.append(
                        f"{path}:{node.body[0].lineno}: narrative docstring"
                    )
    except (OSError, SyntaxError, UnicodeError, tokenize.TokenError) as exc:
        violations.append(f"{path}: could not check Python source: {exc}")
    return sorted(violations)


def validate_source(root: Path) -> list[str]:
    paths = sorted(
        path
        for directory in ("scripts", "tests", ".claude/skills")
        for path in (root / directory).rglob("*.py")
    )
    return [violation for path in paths for violation in source_violations(path)]


if __name__ == "__main__":
    errors, agents, skills = validate(ROOT)
    source_errors = validate_source(ROOT)
    for error in errors + source_errors:
        print(error, file=sys.stderr)
    print(
        f"{agents} agents, {skills} skills, {len(errors)} configuration errors, "
        f"{len(source_errors)} source violations"
    )
    sys.exit(bool(errors or source_errors))
