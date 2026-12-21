import argparse
import hashlib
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
PROJECT = HERE.parents[2]
MAX_RESULTS = 3
MAX_RECORD_BYTES = 4096


@dataclass(frozen=True)
class Lesson:
    tags: tuple[str, ...]
    lesson: str
    evidence: str
    date: str


def short_text(value: object, maximum: int) -> str:
    if not isinstance(value, str):
        raise ValueError("lesson fields must be text")
    result = value.strip()
    if not result or len(result) > maximum or not result.isprintable():
        raise ValueError(f"expected printable text of 1–{maximum} characters")
    return result


def parse_lesson(raw: object) -> Lesson:
    if not isinstance(raw, dict) or set(raw) != {
        "tags",
        "lesson",
        "evidence",
        "date",
    }:
        raise ValueError("invalid lesson fields")
    raw_tags = raw["tags"]
    if not isinstance(raw_tags, list) or not 1 <= len(raw_tags) <= 8:
        raise ValueError("provide 1–8 specific tags")
    tags = tuple(sorted({short_text(tag, 40).lower() for tag in raw_tags}))
    if not all(re.fullmatch(r"[a-z0-9][a-z0-9-]{1,39}", tag) for tag in tags):
        raise ValueError("tags must be lowercase words or hyphenated phrases")
    return Lesson(
        tags,
        short_text(raw["lesson"], 360),
        short_text(raw["evidence"], 360),
        date.fromisoformat(short_text(raw["date"], 10)).isoformat(),
    )


def lesson_id(lesson: Lesson) -> str:
    identity = json.dumps(
        [lesson.tags, lesson.lesson, lesson.evidence], ensure_ascii=True
    )
    return hashlib.sha256(identity.encode()).hexdigest()


def memory_home() -> Path:
    override = os.environ.get("KISS_MEMORY_HOME")
    return (
        Path(override).expanduser() if override else Path.home() / ".kiss" / "lessons"
    )


def scope_directory(home: Path, scope: Scope, project: Path) -> Path:
    if scope == "personal":
        return home / "personal"
    if scope == "project":
        project_id = hashlib.sha256(
            os.path.normcase(str(project.resolve())).encode()
        ).hexdigest()
        return home / "projects" / project_id
    raise ValueError("curated lessons are read-only")


def record(home: Path, scope: Scope, project: Path, lesson: Lesson) -> str:
    directory = scope_directory(home, scope, project)
    home.mkdir(mode=0o700, parents=True, exist_ok=True)
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    identity = lesson_id(lesson)
    target = directory / f"{identity}.json"
    if target.exists():
        if lesson_id(read_record(target)) == identity:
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


def read_record(path: Path) -> Lesson:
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
    lesson = parse_lesson(json.loads(data))
    if path.stem != lesson_id(lesson):
        raise ValueError("record identity mismatch")
    return lesson


def load_scope(directory: Path) -> tuple[list[Lesson], int]:
    lessons: list[Lesson] = []
    skipped = 0
    for path in sorted(directory.glob("*.json")):
        try:
            lessons.append(read_record(path))
        except (ValueError, OSError, UnicodeError):
            skipped += 1
    return lessons, skipped


def curated_lessons() -> list[Lesson]:
    raw: object = json.loads((HERE / "lessons.json").read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise ValueError("curated lessons must be a list")
    return [parse_lesson(item) for item in raw]


def search(
    home: Path, project: Path, query: str
) -> tuple[list[tuple[Scope, Lesson]], int]:
    words = set(re.findall(r"[a-z0-9][a-z0-9-]*", query.lower()))
    project_lessons, project_skipped = load_scope(
        scope_directory(home, "project", project)
    )
    personal_lessons, personal_skipped = load_scope(
        scope_directory(home, "personal", project)
    )
    sources: list[tuple[Scope, list[Lesson]]] = [
        ("project", project_lessons),
        ("personal", personal_lessons),
        ("curated", curated_lessons()),
    ]
    candidates = [(scope, lesson) for scope, lessons in sources for lesson in lessons]
    candidates.sort(key=lambda item: -len(words.intersection(item[1].tags)))
    selected: list[tuple[Scope, Lesson]] = []
    seen: set[str] = set()
    for scope, lesson in candidates:
        if not words.intersection(lesson.tags) or lesson.lesson in seen:
            continue
        selected.append((scope, lesson))
        seen.add(lesson.lesson)
        if len(selected) == MAX_RESULTS:
            break
    return selected, project_skipped + personal_skipped


def forget(home: Path, scope: Scope, project: Path, identity: str) -> bool:
    if not re.fullmatch(r"[a-f0-9]{64}", identity):
        raise ValueError("invalid lesson ID")
    path = scope_directory(home, scope, project) / f"{identity}.json"
    if not path.exists():
        return False
    path.unlink()
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Local KISS lesson notebook")
    commands = parser.add_subparsers(dest="action", required=True)
    find = commands.add_parser("search")
    find.add_argument("query")
    save = commands.add_parser("record")
    save.add_argument("--tag", action="append", required=True)
    save.add_argument("--lesson", required=True)
    save.add_argument("--evidence", required=True)
    save.add_argument("--scope", choices=("project", "personal"), default="project")
    remove = commands.add_parser("forget")
    remove.add_argument("id")
    remove.add_argument("--scope", choices=("project", "personal"), default="project")
    args = parser.parse_args()
    if os.environ.get("KISS_MEMORY", "").lower() == "off":
        print(json.dumps({"status": "disabled"}))
        return 0
    try:
        home = memory_home()
        if args.action == "search":
            query = short_text(args.query, 300) if args.query.strip() else ""
            matches, skipped = search(home, PROJECT, query)
            print(
                json.dumps(
                    {
                        "status": "ok",
                        "lessons": [
                            {"id": lesson_id(lesson), "scope": scope, **asdict(lesson)}
                            for scope, lesson in matches
                        ],
                        "skipped_records": skipped,
                    }
                )
            )
        elif args.action == "record":
            lesson = parse_lesson(
                {
                    "tags": args.tag,
                    "lesson": args.lesson,
                    "evidence": args.evidence,
                    "date": date.today().isoformat(),
                }
            )
            print(
                json.dumps(
                    {
                        "status": "recorded",
                        "id": record(home, args.scope, PROJECT, lesson),
                        "scope": args.scope,
                    }
                )
            )
        else:
            removed = forget(home, args.scope, PROJECT, args.id)
            print(json.dumps({"status": "removed" if removed else "not_found"}))
    except (OSError, ValueError, UnicodeError) as exc:
        print(f"Knowledge unavailable: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
