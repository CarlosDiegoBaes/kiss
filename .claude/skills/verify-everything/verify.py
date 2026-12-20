from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from typing import Any

DEFAULT_TIMEOUT = 120
OUTPUT_LIMIT = 4000


def unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def require_keys(value: Any, required: set[str], optional: set[str], label: str) -> None:
    if not isinstance(value, dict) or not required <= value.keys() or value.keys() - required - optional:
        raise ValueError(f"{label}: expected keys {sorted(required)}, optional {sorted(optional)}")


def nonempty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip()) and "\x00" not in value


def unique_strings(value: Any, label: str) -> list[str]:
    if not isinstance(value, list) or not value or not all(nonempty_string(item) for item in value):
        raise ValueError(f"{label}: expected a nonempty list of strings")
    if len(set(value)) != len(value):
        raise ValueError(f"{label}: duplicate values")
    return value


def read_plan(path: Path) -> dict[str, Any]:
    plan = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    require_keys(plan, {"requirements", "inputs", "checks"}, set(), "plan")
    unique_strings(plan["inputs"], "inputs")
    requirements = plan["requirements"]
    if not isinstance(requirements, dict) or not requirements or not all(
        nonempty_string(key) and nonempty_string(value) for key, value in requirements.items()
    ):
        raise ValueError("requirements: expected nonempty ID-to-description object")
    checks = plan["checks"]
    if not isinstance(checks, list):
        raise ValueError("checks: expected a list")
    ids: set[str] = set()
    for check in checks:
        require_keys(check, {"id", "requirements", "argv"}, {"timeout_seconds"}, "check")
        check_id = check["id"]
        if not nonempty_string(check_id) or check_id in ids:
            raise ValueError("check: missing or duplicate ID")
        ids.add(check_id)
        linked = unique_strings(check["requirements"], f"{check_id} requirements")
        if set(linked) - requirements.keys():
            raise ValueError(f"{check_id}: unknown requirement ID")
        argv = check["argv"]
        if not isinstance(argv, list) or not argv or not nonempty_string(argv[0]) or not all(
            isinstance(arg, str) and "\x00" not in arg for arg in argv
        ):
            raise ValueError(f"{check_id}: argv must contain executable and string arguments")
        timeout = check.get("timeout_seconds", DEFAULT_TIMEOUT)
        if type(timeout) is not int or not 1 <= timeout <= 3600:
            raise ValueError(f"{check_id}: timeout_seconds must be an integer from 1 to 3600")
    return plan


def file_digest(path: Path) -> str:
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def fingerprint(root: Path, inputs: list[str]) -> dict[str, str]:
    hashes: dict[str, str] = {}
    seen: set[Path] = set()
    for name in inputs:
        relative = Path(name)
        path = root / relative
        resolved = path.resolve(strict=True)
        if relative.is_absolute() or not resolved.is_relative_to(root) or not resolved.is_file():
            raise ValueError(f"input must be a file inside --root: {name}")
        if resolved in seen:
            raise ValueError(f"duplicate resolved input: {name}")
        seen.add(resolved)
        hashes[name] = file_digest(resolved)
    return hashes


def inspect_output(stream: Any, include_output: bool) -> dict[str, Any]:
    stream.seek(0)
    digest = hashlib.file_digest(stream, "sha256").hexdigest()
    size = stream.seek(0, 2)
    summary = {"sha256": digest, "bytes": size}
    if include_output:
        stream.seek(max(0, size - OUTPUT_LIMIT))
        summary["tail"] = stream.read().decode("utf-8", errors="replace")
        summary["truncated"] = size > OUTPUT_LIMIT
    return summary


def run_check(root: Path, check: dict[str, Any], include_output: bool) -> dict[str, Any]:
    result = {
        "id": check["id"], "requirements": check["requirements"], "argv": check["argv"],
        "status": "unknown", "exit_code": None,
    }
    started = time.monotonic()
    with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
        try:
            process = subprocess.run(
                check["argv"], cwd=root, stdin=subprocess.DEVNULL,
                stdout=stdout, stderr=stderr, shell=False,
                timeout=check.get("timeout_seconds", DEFAULT_TIMEOUT),
                check=False,
            )
            result["exit_code"] = process.returncode
            result["status"] = "pass" if process.returncode == 0 else "fail"
        except subprocess.TimeoutExpired:
            result["reason"] = "timeout"
        except OSError as exc:
            result["reason"] = f"could not execute: {exc}"
        result["stdout"] = inspect_output(stdout, include_output)
        result["stderr"] = inspect_output(stderr, include_output)
    result["duration_seconds"] = round(time.monotonic() - started, 3)
    return result


def plan_digest(plan: dict[str, Any]) -> str:
    return hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()


def verify(root: Path, plan: dict[str, Any], include_output: bool = False) -> dict[str, Any]:
    before = fingerprint(root, plan["inputs"])
    results = []
    integrity = "unchanged"
    for check in plan["checks"]:
        if integrity != "unchanged":
            results.append({"id": check["id"], "requirements": check["requirements"],
                            "argv": check["argv"], "status": "unknown", "exit_code": None,
                            "reason": "declared inputs changed during verification"})
            continue
        results.append(run_check(root, check, include_output))
        try:
            if fingerprint(root, plan["inputs"]) != before:
                integrity = "changed"
        except (OSError, ValueError):
            integrity = "unreadable"

    requirements = {}
    for key, description in plan["requirements"].items():
        linked = [result for result in results if key in result["requirements"]]
        if any(result["status"] == "fail" for result in linked):
            status = "fail"
        elif integrity != "unchanged" or not linked or any(result["status"] != "pass" for result in linked):
            status = "unknown"
        else:
            status = "pass"
        requirements[key] = {
            "description": description, "status": status,
            "checks": [result["id"] for result in linked],
        }
    statuses = {requirement["status"] for requirement in requirements.values()}
    status = "fail" if "fail" in statuses else "unknown" if "unknown" in statuses else "pass"
    return {
        "schema_version": 1,
        "status": status,
        "scope": "declared command exit results only; semantic adequacy requires review",
        "plan_sha256": plan_digest(plan),
        "input_sha256": before,
        "input_integrity": integrity,
        "requirements": requirements,
        "checks": results,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run approved acceptance checks and collect command evidence.")
    parser.add_argument("--root", type=Path, required=True, help="authorized working directory")
    parser.add_argument("--plan", type=Path, required=True, help="reviewed JSON acceptance plan")
    parser.add_argument("--expect-plan-sha256", help="reject a modified acceptance plan before executing any commands")
    parser.add_argument("--include-output", action="store_true", help="include local output tails (may contain sensitive data)")
    args = parser.parse_args()
    try:
        root = args.root.resolve(strict=True)
        if not root.is_dir():
            raise ValueError("--root is not a directory")
        plan = read_plan(args.plan)
        if args.expect_plan_sha256 is not None and plan_digest(plan) != args.expect_plan_sha256:
            raise ValueError("acceptance plan changed; restore the original plan before repair verification")
        receipt = verify(root, plan, args.include_output)
    except (OSError, ValueError, RuntimeError) as exc:
        print(json.dumps({"schema_version": 1, "status": "unknown", "reason": str(exc)}, indent=2))
        return 2
    print(json.dumps(receipt, indent=2))
    return {"pass": 0, "fail": 1, "unknown": 2}[receipt["status"]]


if __name__ == "__main__":
    sys.exit(main())
