import argparse
import hashlib
import io
import json
import os
import re
import sys
import tempfile
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path
from typing import Literal

Scope = Literal["project", "personal", "curated"]
HERE = Path(__file__).resolve().parent
MAX_RESULTS = 3
MAX_RECORD_BYTES = 4096


@dataclass(frozen=True)
class Lesson:
    tags: tuple[str, ...]
    lesson: str
    evidence: str
    date: str
    source_project: str | None = None
    personal_approved: bool = False


def short_text(value: object, maximum: int) -> str:
    if not isinstance(value, str):
        raise ValueError("lesson fields must be text")
    result = value.strip()
    if not result or len(result) > maximum or not result.isprintable():
        raise ValueError(f"expected printable text of 1-{maximum} characters")
    return result


def parse_lesson(raw: object, scope: Scope, project_id: str | None = None) -> Lesson:
    fields = {"tags", "lesson", "evidence", "date"}
    provenance_fields = {"source_project", "personal_approved"}
    if not isinstance(raw, dict):
        raise ValueError("invalid lesson fields")
    keys = set(raw)
    source_project = project_id
    personal_approved = False
    if scope == "personal":
        if keys != fields | provenance_fields or raw["personal_approved"] is not True:
            raise ValueError("personal record lacks explicit approval or provenance")
        source_project = short_text(raw["source_project"], 64)
        if not re.fullmatch(r"[a-f0-9]{64}", source_project):
            raise ValueError("invalid personal source project")
        personal_approved = True
    elif scope == "project" and keys == fields | provenance_fields:
        if raw["source_project"] != project_id or raw["personal_approved"] is not False:
            raise ValueError("project record provenance mismatch")
    elif keys != fields:
        raise ValueError("invalid lesson fields")
    raw_tags = raw["tags"]
    if not isinstance(raw_tags, list) or not 1 <= len(raw_tags) <= 8:
        raise ValueError("provide 1-8 specific tags")
    tags = tuple(sorted({short_text(tag, 40).lower() for tag in raw_tags}))
    if not all(re.fullmatch(r"[a-z0-9][a-z0-9-]{1,39}", tag) for tag in tags):
        raise ValueError("tags must be lowercase words or hyphenated phrases")
    return Lesson(
        tags,
        short_text(raw["lesson"], 360),
        short_text(raw["evidence"], 360),
        date.fromisoformat(short_text(raw["date"], 10)).isoformat(),
        source_project,
        personal_approved,
    )


def lesson_id(lesson: Lesson) -> str:
    fields: list[object] = [lesson.tags, lesson.lesson, lesson.evidence]
    if lesson.personal_approved:
        fields.append(lesson.source_project)
    identity = json.dumps(fields, ensure_ascii=True)
    return hashlib.sha256(identity.encode()).hexdigest()


def project_root(cwd: Path) -> Path:
    root = cwd.resolve()
    for candidate in (root, *root.parents):
        marker = candidate / ".git"
        if marker.is_dir() or marker.is_file():
            return candidate
    return root


def project_identity(project: Path) -> str:
    return hashlib.sha256(os.path.normcase(str(project.resolve())).encode()).hexdigest()


def memory_home() -> Path:
    override = os.environ.get("KISS_MEMORY_HOME")
    return (
        Path(override).expanduser() if override else Path.home() / ".kiss" / "lessons"
    )


def scope_directory(home: Path, scope: Scope, project: Path) -> Path:
    if scope == "personal":
        return home / "personal"
    if scope == "project":
        return home / "projects" / project_identity(project)
    raise ValueError("curated lessons are read-only")


def record(home: Path, scope: Scope, project: Path, lesson: Lesson) -> str:
    directory = scope_directory(home, scope, project)
    home.mkdir(mode=0o700, parents=True, exist_ok=True)
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    identity = lesson_id(lesson)
    target = directory / f"{identity}.json"
    try:
        existing = read_record(target, scope, project_identity(project))
    except (ValueError, FileNotFoundError, RecursionError):
        pass
    else:
        if lesson_id(existing) == identity:
            return identity
        raise ValueError("existing record is inconsistent")
    fd, name = tempfile.mkstemp(dir=directory)
    temporary = Path(name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(asdict(lesson), file, ensure_ascii=False, indent=2)
            file.write("\n")
        os.replace(temporary, target)
    finally:
        temporary.unlink(missing_ok=True)
    return identity


def read_record(path: Path, scope: Scope, project_id: str) -> Lesson:
    if (
        path.is_symlink()
        or not path.is_file()
        or path.stat().st_size > MAX_RECORD_BYTES
    ):
        raise ValueError("invalid record file")
    with path.open("rb") as file:
        data = file.read(MAX_RECORD_BYTES + 1)
    if len(data) > MAX_RECORD_BYTES:
        raise ValueError("record exceeds size limit")
    lesson = parse_lesson(json.loads(data), scope, project_id)
    if path.stem != lesson_id(lesson):
        raise ValueError("record identity mismatch")
    return lesson


def load_scope(
    directory: Path, scope: Scope, project_id: str
) -> tuple[list[Lesson], int]:
    lessons: list[Lesson] = []
    skipped = 0
    for path in sorted(directory.glob("*.json")):
        try:
            lessons.append(read_record(path, scope, project_id))
        except (ValueError, OSError, RecursionError):
            skipped += 1
    return lessons, skipped


def curated_lessons() -> tuple[list[Lesson], int]:
    try:
        raw: object = json.loads((HERE / "lessons.json").read_text(encoding="utf-8"))
    except (OSError, ValueError, RecursionError):
        return [], 1
    if not isinstance(raw, list):
        return [], 1
    lessons: list[Lesson] = []
    skipped = 0
    for item in raw:
        try:
            lessons.append(parse_lesson(item, "curated"))
        except (ValueError, RecursionError):
            skipped += 1
    return lessons, skipped


def query_tags(query: str) -> set[str]:
    words = re.findall(r"[a-z0-9]+", query.lower())
    tags: set[str] = set()
    for start in range(len(words)):
        for end in range(start + 1, len(words) + 1):
            phrase = "-".join(words[start:end])
            if len(phrase) > 40:
                break
            tags.add(phrase)
    return tags


def search(
    home: Path, project: Path, query: str
) -> tuple[list[tuple[Scope, Lesson]], int]:
    words = query_tags(query)
    project_id = project_identity(project)
    project_lessons, project_skipped = load_scope(
        scope_directory(home, "project", project), "project", project_id
    )
    personal_lessons, personal_skipped = load_scope(
        scope_directory(home, "personal", project), "personal", project_id
    )
    curated, curated_skipped = curated_lessons()
    sources: list[tuple[Scope, list[Lesson]]] = [
        ("project", project_lessons),
        ("curated", curated),
        ("personal", personal_lessons),
    ]
    candidates = [(scope, lesson) for scope, lessons in sources for lesson in lessons]
    candidates.sort(key=lambda item: -len(words.intersection(item[1].tags)))
    selected: list[tuple[Scope, Lesson]] = []
    seen: set[str] = set()
    for scope, lesson in candidates:
        identity = lesson_id(lesson)
        if not words.intersection(lesson.tags) or identity in seen:
            continue
        selected.append((scope, lesson))
        seen.add(identity)
        if len(selected) == MAX_RESULTS:
            break
    return selected, project_skipped + personal_skipped + curated_skipped


def forget(home: Path, scope: Scope, project: Path, identity: str) -> bool:
    if not re.fullmatch(r"[a-f0-9]{64}", identity):
        raise ValueError("invalid lesson ID")
    path = scope_directory(home, scope, project) / f"{identity}.json"
    try:
        path.unlink()
    except FileNotFoundError:
        return False
    return True


def main() -> int:
    if isinstance(sys.stderr, io.TextIOWrapper):
        sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description="Local KISS lesson notebook")
    commands = parser.add_subparsers(dest="action", required=True)
    find = commands.add_parser("search")
    find.add_argument("query")
    save = commands.add_parser("record")
    save.add_argument("--tag", action="append", required=True)
    save.add_argument("--lesson", required=True)
    save.add_argument("--evidence", required=True)
    save.add_argument("--scope", choices=("project", "personal"), default="project")
    save.add_argument("--approve-personal", action="store_true")
    remove = commands.add_parser("forget")
    remove.add_argument("id")
    remove.add_argument("--scope", choices=("project", "personal"), default="project")
    args = parser.parse_args()
    if os.environ.get("KISS_MEMORY", "").lower() == "off":
        print(json.dumps({"status": "disabled"}))
        return 0
    try:
        home = memory_home()
        project = project_root(Path.cwd())
        source = project_identity(project)
        if args.action == "search":
            query = " ".join(args.query.split())
            if query:
                query = short_text(query, 300)
            matches, skipped = search(home, project, query)
            print(
                json.dumps(
                    {
                        "status": "ok",
                        "project_id": source,
                        "lessons": [
                            {"id": lesson_id(lesson), "scope": scope, **asdict(lesson)}
                            for scope, lesson in matches
                        ],
                        "skipped_records": skipped,
                    }
                )
            )
        elif args.action == "record":
            if args.scope == "personal" and not args.approve_personal:
                raise ValueError("personal recording requires --approve-personal")
            if args.scope != "personal" and args.approve_personal:
                raise ValueError("--approve-personal requires --scope personal")
            lesson = parse_lesson(
                {
                    "tags": args.tag,
                    "lesson": args.lesson,
                    "evidence": args.evidence,
                    "date": date.today().isoformat(),
                    "source_project": source,
                    "personal_approved": args.approve_personal,
                },
                args.scope,
                source,
            )
            print(
                json.dumps(
                    {
                        "status": "recorded",
                        "id": record(home, args.scope, project, lesson),
                        "scope": args.scope,
                        "source_project": source,
                    }
                )
            )
        else:
            removed = forget(home, args.scope, project, args.id)
            print(json.dumps({"status": "removed" if removed else "not_found"}))
    except (OSError, ValueError, RecursionError) as exc:
        print(f"Knowledge unavailable: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
