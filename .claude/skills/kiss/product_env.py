import argparse
import json
import platform
import re
import shutil
from collections.abc import Callable, Sequence
from pathlib import Path

PROFILES: dict[str, tuple[str, ...]] = {
    "web": ("node", "npm", "pnpm", "bun", "python", "docker"),
    "desktop": ("node", "npm", "cargo", "dotnet", "python", "swift"),
    "mobile": ("flutter", "dart", "adb", "java", "gradle", "xcodebuild", "node"),
    "game": (
        "godot",
        "Godot",
        "Unity",
        "UnrealEditor",
        "RobloxStudio",
        "rojo",
        "rokit",
        "blender",
    ),
    "service": ("python", "node", "npm", "go", "cargo", "dotnet", "docker"),
    "other": (),
}
MARKERS = (
    "package.json",
    "package-lock.json",
    "pnpm-lock.yaml",
    "bun.lock",
    "pyproject.toml",
    "requirements.txt",
    "Cargo.toml",
    "go.mod",
    "pubspec.yaml",
    "project.godot",
    "ProjectSettings/ProjectVersion.txt",
    "default.project.json",
    "rokit.toml",
    "Dockerfile",
    "compose.yaml",
    "android",
    "ios",
    ".mcp.json",
    ".git",
)
BASE_TOOLS = ("git", "claude")
FIND_ON_PATH = Callable[[str], str | None]


def inventory(
    project: Path,
    target: str,
    required: Sequence[str],
    find: FIND_ON_PATH = shutil.which,
) -> dict[str, object]:
    if target not in PROFILES:
        raise ValueError(f"Unknown target: {target}")
    root = project.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Project must be a directory.")
    if any(
        not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.+-]{0,79}", name) for name in required
    ):
        raise ValueError(
            "Required tools must be executable names, not commands or paths."
        )
    names = dict.fromkeys((*BASE_TOOLS, *PROFILES[target], *required))
    found = {name: find(name) for name in names}
    missing = [name for name in dict.fromkeys(required) if found[name] is None]
    return {
        "target": target,
        "project": str(root),
        "host": {"system": platform.system(), "machine": platform.machine()},
        "project_markers": [marker for marker in MARKERS if (root / marker).exists()],
        "path_inventory": found,
        "required_on_path": list(dict.fromkeys(required)),
        "required_not_on_path": missing,
        "runtime_status": "unverified",
        "connector_status": "unverified",
        "release_artifact_status": "unverified",
        "limits": (
            "PATH and root-file signals only; absent executables may be installed elsewhere. "
            "Profile entries are optional candidates, not required packages. "
            "No tools executed, installed, connected or tested."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Read-only product environment inventory."
    )
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument("--target", choices=PROFILES, required=True)
    parser.add_argument("--require", action="append", default=[])
    args = parser.parse_args()
    try:
        report = inventory(args.project, args.target, args.require)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Inventory failed: {exc}\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
