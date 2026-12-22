import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

DOCUMENTS = (
    "SCOPE.md",
    "REQUIREMENTS.md",
    "ARCHITECTURE.md",
    "DIAGRAMS.md",
    "DECISIONS.md",
    "ACCEPTANCE.md",
)
MAX_DOCUMENT_BYTES = 2 * 1024 * 1024


def digest_text(text: str) -> str:
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def load_document(path: Path) -> str:
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"missing or invalid blueprint document: {path.name}")
    with path.open("rb") as file:
        data = file.read(MAX_DOCUMENT_BYTES + 1)
    if len(data) > MAX_DOCUMENT_BYTES:
        raise ValueError(f"blueprint document exceeds size limit: {path.name}")
    text = data.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
    if not text.strip():
        raise ValueError(f"empty blueprint document: {path.name}")
    return text


def fingerprint(root: Path, proposed: bool) -> tuple[str, dict[str, str]]:
    root = root.resolve(strict=True)
    directory = root / ".kiss" / "blueprint"
    if proposed:
        directory /= "proposed"
    if not directory.resolve().is_relative_to(root):
        raise ValueError("blueprint directory resolves outside the project")
    hashes: dict[str, str] = {}
    for name in DOCUMENTS:
        content = load_document(directory / name)
        if name == "DIAGRAMS.md":
            diagrams = re.findall(
                r"^[ ]{0,3}```mermaid[ \t]*\n(.*?)^[ ]{0,3}```[ \t]*$",
                content,
                flags=re.MULTILINE | re.DOTALL,
            )
            if not any(diagram.strip() for diagram in diagrams):
                raise ValueError("DIAGRAMS.md needs a nonempty fenced Mermaid drawing")
        hashes[name] = digest_text(content)
    canonical = json.dumps(hashes, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest(), hashes


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only KISS blueprint fingerprint")
    parser.add_argument("action", choices=("snapshot", "check"))
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--proposed", action="store_true")
    parser.add_argument("--expected-sha256")
    args = parser.parse_args()
    expected: str | None = args.expected_sha256
    if args.action == "check":
        if expected is None or not re.fullmatch(r"[a-f0-9]{64}", expected):
            parser.error("check requires a lowercase 64-hex --expected-sha256")
    elif expected is not None:
        parser.error("--expected-sha256 is only for check")

    try:
        actual, hashes = fingerprint(args.root, args.proposed)
    except (OSError, ValueError) as exc:
        print(json.dumps({"status": "invalid", "error": str(exc)}))
        return 2
    matches = expected is None or actual == expected
    print(
        json.dumps(
            {
                "status": "ok" if matches else "mismatch",
                "blueprint_sha256": actual,
                "expected_sha256": expected,
                "proposed": args.proposed,
                "files": hashes,
            }
        )
    )
    return 0 if matches else 1


if __name__ == "__main__":
    sys.exit(main())
