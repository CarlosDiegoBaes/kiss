from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from types import FrameType
from typing import Literal, NotRequired, Protocol, TypedDict, TypeGuard, cast

if sys.platform == "win32":
    from windows_job import WindowsJob

DEFAULT_TIMEOUT = 120
OUTPUT_LIMIT = 4000
PATTERN_OUTPUT_LIMIT = 8 * 1024 * 1024
PatternField = Literal["must_match", "must_not_match"]
Status = Literal["pass", "fail", "unknown"]
Cleanup = Literal["windows_job", "posix_process_group", "failed"]
Integrity = Literal["unchanged", "changed", "unreadable"]
PATTERN_FIELDS: tuple[PatternField, ...] = ("must_match", "must_not_match")


class OutputStream(Protocol):
    def seek(self, offset: int, whence: int = 0, /) -> int: ...
    def read(self, size: int = -1, /) -> bytes: ...
    def readinto(self, buffer: bytearray, /) -> int: ...
    def readable(self) -> bool: ...


class ProcessJob(Protocol):
    def attach(self, pid: int) -> None: ...
    def close(self) -> None: ...


class Check(TypedDict):
    id: str
    requirements: list[str]
    argv: list[str]
    timeout_seconds: NotRequired[int]
    must_match: NotRequired[str]
    must_not_match: NotRequired[str]


class Plan(TypedDict):
    requirements: dict[str, str]
    inputs: list[str]
    checks: list[Check]
    locked_inputs: NotRequired[list[str]]


class OutputSummary(TypedDict):
    sha256: str
    bytes: int
    tail: NotRequired[str]
    truncated: NotRequired[bool]


class PatternResult(TypedDict):
    field: PatternField
    pattern: str
    status: Status
    reason: NotRequired[str]


class CheckResult(TypedDict):
    id: str
    requirements: list[str]
    argv: list[str]
    status: Status
    exit_code: int | None
    cleanup: NotRequired[Cleanup]
    reason: NotRequired[str]
    output_patterns: NotRequired[list[PatternResult]]
    stdout: NotRequired[OutputSummary]
    stderr: NotRequired[OutputSummary]
    duration_seconds: NotRequired[float]


class LockedInputChange(TypedDict):
    path: str
    baseline_sha256: str
    current_sha256: str | None


class RequirementResult(TypedDict):
    description: str
    status: Status
    checks: list[str]


class Receipt(TypedDict):
    schema_version: int
    status: Status
    plan_sha256: str
    locked_input_changes: list[LockedInputChange]
    checks: list[CheckResult]
    scope: NotRequired[str]
    locked_inputs: NotRequired[list[str]]
    input_sha256: NotRequired[dict[str, str]]
    input_integrity: NotRequired[Integrity]
    requirements: NotRequired[dict[str, RequirementResult]]
    reason: NotRequired[str]
    signal: NotRequired[int]


def unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def require_keys(
    value: object, required: set[str], optional: set[str], label: str
) -> dict[str, object]:
    if (
        not isinstance(value, dict)
        or not required <= value.keys()
        or value.keys() - required - optional
    ):
        raise ValueError(
            f"{label}: expected keys {sorted(required)}, optional {sorted(optional)}"
        )
    return value


def nonempty_string(value: object) -> TypeGuard[str]:
    return isinstance(value, str) and bool(value.strip()) and "\x00" not in value


def unique_strings(value: object, label: str) -> list[str]:
    if (
        not isinstance(value, list)
        or not value
        or not all(nonempty_string(item) for item in value)
    ):
        raise ValueError(f"{label}: expected a nonempty list of strings")
    if len(set(value)) != len(value):
        raise ValueError(f"{label}: duplicate values")
    return value


def read_plan(path: Path) -> Plan:
    raw: object = json.loads(
        path.read_text(encoding="utf-8"), object_pairs_hook=unique_object
    )
    plan = require_keys(
        raw, {"requirements", "inputs", "checks"}, {"locked_inputs"}, "plan"
    )
    inputs = unique_strings(plan["inputs"], "inputs")
    if "locked_inputs" in plan:
        locked = unique_strings(plan["locked_inputs"], "locked_inputs")
        if set(locked) - set(inputs):
            raise ValueError("locked_inputs must be an exact subset of inputs")
    requirements = plan["requirements"]
    if (
        not isinstance(requirements, dict)
        or not requirements
        or not all(
            nonempty_string(key) and nonempty_string(value)
            for key, value in requirements.items()
        )
    ):
        raise ValueError("requirements: expected nonempty ID-to-description object")
    checks = plan["checks"]
    if not isinstance(checks, list):
        raise ValueError("checks: expected a list")
    ids: set[str] = set()
    for raw_check in checks:
        check = require_keys(
            raw_check,
            {"id", "requirements", "argv"},
            {"timeout_seconds", *PATTERN_FIELDS},
            "check",
        )
        check_id = check["id"]
        if not nonempty_string(check_id) or check_id in ids:
            raise ValueError("check: missing or duplicate ID")
        ids.add(check_id)
        linked = unique_strings(check["requirements"], f"{check_id} requirements")
        if set(linked) - requirements.keys():
            raise ValueError(f"{check_id}: unknown requirement ID")
        argv = check["argv"]
        if (
            not isinstance(argv, list)
            or not argv
            or not nonempty_string(argv[0])
            or not all(isinstance(arg, str) and "\x00" not in arg for arg in argv)
        ):
            raise ValueError(
                f"{check_id}: argv must contain executable and string arguments"
            )
        timeout = check.get("timeout_seconds", DEFAULT_TIMEOUT)
        if type(timeout) is not int or not 1 <= timeout <= 3600:
            raise ValueError(
                f"{check_id}: timeout_seconds must be an integer from 1 to 3600"
            )
        for field in PATTERN_FIELDS:
            if field in check:
                pattern = check[field]
                if not nonempty_string(pattern):
                    raise ValueError(
                        f"{check_id}: {field} must be a nonempty regex string"
                    )
                try:
                    re.compile(pattern)
                except re.error as exc:
                    raise ValueError(f"{check_id}: invalid {field}: {exc}") from exc
    return cast(Plan, plan)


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
        if (
            relative.is_absolute()
            or not resolved.is_relative_to(root)
            or not resolved.is_file()
        ):
            raise ValueError(f"input must be a file inside --root: {name}")
        if resolved in seen:
            raise ValueError(f"duplicate resolved input: {name}")
        seen.add(resolved)
        hashes[name] = file_digest(resolved)
    return hashes


def inspect_output(stream: OutputStream, include_output: bool) -> OutputSummary:
    stream.seek(0)
    digest = hashlib.file_digest(stream, "sha256").hexdigest()
    size = stream.seek(0, 2)
    summary: OutputSummary = {"sha256": digest, "bytes": size}
    if include_output:
        stream.seek(max(0, size - OUTPUT_LIMIT))
        summary["tail"] = stream.read().decode("utf-8", errors="replace")
        summary["truncated"] = size > OUTPUT_LIMIT
    return summary


class Cancellation:
    def __init__(self) -> None:
        self.signum: int | None = None

    def request(self, signum: int, _frame: FrameType | None) -> None:
        self.signum = signum


def wait_for_check(
    process: subprocess.Popen[bytes], timeout: int, cancellation: Cancellation
) -> int | None:
    deadline = time.monotonic() + timeout
    while cancellation.signum is None:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise subprocess.TimeoutExpired(process.args, timeout)
        try:
            return process.wait(timeout=min(remaining, 0.1))
        except subprocess.TimeoutExpired:
            continue
    return None


def cleanup_check(
    process: subprocess.Popen[bytes] | None, job: ProcessJob | None
) -> Cleanup:
    if job is not None:
        job.close()
        if process is not None:
            if process.stdin is not None and not process.stdin.closed:
                process.stdin.close()
            process.wait(timeout=5)
        return "windows_job"
    if sys.platform != "win32" and process is not None:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait(timeout=5)
    return "posix_process_group"


def output_pattern_results(
    check: Check, stdout: OutputStream, stderr: OutputStream
) -> list[PatternResult]:
    patterns = [(field, check[field]) for field in PATTERN_FIELDS if field in check]
    if not patterns:
        return []
    stdout.seek(0)
    stderr.seek(0)
    out = stdout.read(PATTERN_OUTPUT_LIMIT + 1)
    err = stderr.read(max(0, PATTERN_OUTPUT_LIMIT + 1 - len(out)))
    if len(out) + len(err) > PATTERN_OUTPUT_LIMIT:
        return [
            {
                "field": field,
                "pattern": pattern,
                "status": "unknown",
                "reason": "combined output exceeds pattern scan limit",
            }
            for field, pattern in patterns
        ]
    output = (
        out.decode("utf-8", errors="replace")
        + "\n"
        + err.decode("utf-8", errors="replace")
    )
    return [
        {
            "field": field,
            "pattern": pattern,
            "status": "pass"
            if bool(re.search(pattern, output)) == (field == "must_match")
            else "fail",
        }
        for field, pattern in patterns
    ]


def run_check(
    root: Path, check: Check, include_output: bool, cancellation: Cancellation
) -> CheckResult:
    result: CheckResult = {
        "id": check["id"],
        "requirements": check["requirements"],
        "argv": check["argv"],
        "status": "unknown",
        "exit_code": None,
    }
    started = time.monotonic()
    process: subprocess.Popen[bytes] | None = None
    job: ProcessJob | None = None
    with (
        tempfile.TemporaryDirectory() as control,
        tempfile.TemporaryFile() as stdout,
        tempfile.TemporaryFile() as stderr,
    ):
        error_file = Path(control) / "launch-error.txt"
        try:
            if sys.platform == "win32":
                job = WindowsJob()
                worker = Path(__file__).with_name("windows_job.py").resolve()
                process = subprocess.Popen(
                    [sys.executable, str(worker), str(error_file), *check["argv"]],
                    cwd=root,
                    stdin=subprocess.PIPE,
                    stdout=stdout,
                    stderr=stderr,
                    shell=False,
                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,
                )
                job.attach(process.pid)
                assert process.stdin is not None
                if cancellation.signum is None:
                    process.stdin.write(b"1")
                process.stdin.close()
            else:
                process = subprocess.Popen(
                    check["argv"],
                    cwd=root,
                    stdin=subprocess.DEVNULL,
                    stdout=stdout,
                    stderr=stderr,
                    shell=False,
                    start_new_session=True,
                )
            result["exit_code"] = wait_for_check(
                process, check.get("timeout_seconds", DEFAULT_TIMEOUT), cancellation
            )
            if cancellation.signum is not None:
                result["status"] = "unknown"
                result["reason"] = "interrupted"
            elif error_file.exists():
                result["exit_code"] = None
                result["reason"] = (
                    f"could not execute: {error_file.read_text(encoding='utf-8')}"
                )
            else:
                result["status"] = "pass" if result["exit_code"] == 0 else "fail"
        except subprocess.TimeoutExpired:
            result["reason"] = "timeout"
        except (OSError, subprocess.SubprocessError) as exc:
            result["reason"] = f"could not execute: {exc}"
        finally:
            if process is not None or job is not None:
                try:
                    result["cleanup"] = cleanup_check(process, job)
                except (OSError, subprocess.SubprocessError) as exc:
                    result["cleanup"] = "failed"
                    result["status"] = "unknown"
                    result["reason"] = (
                        f"{result.get('reason', 'check finished')}; process cleanup failed: {exc}"
                    )
                    if process is not None:
                        try:
                            process.kill()
                            process.wait(timeout=5)
                        except (OSError, subprocess.SubprocessError):
                            pass
        patterns = (
            output_pattern_results(check, stdout, stderr)
            if result["exit_code"] is not None and result.get("cleanup") != "failed"
            else []
        )
        if patterns:
            result["output_patterns"] = patterns
            if result["status"] == "pass":
                statuses = {item["status"] for item in patterns}
                if "fail" in statuses:
                    result["status"] = "fail"
                    result["reason"] = "output pattern requirement failed"
                elif "unknown" in statuses:
                    result["status"] = "unknown"
                    result["reason"] = "output pattern requirement inconclusive"
        if result.get("cleanup") != "failed":
            result["stdout"] = inspect_output(stdout, include_output)
            result["stderr"] = inspect_output(stderr, include_output)
    result["duration_seconds"] = round(time.monotonic() - started, 3)
    return result


def plan_digest(plan: Plan) -> str:
    return hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()


def read_baseline(path: Path, plan: Plan) -> dict[str, str]:
    receipt: object = json.loads(
        path.read_text(encoding="utf-8"), object_pairs_hook=unique_object
    )
    if not isinstance(receipt, dict) or receipt.get("schema_version") != 1:
        raise ValueError("invalid baseline receipt")
    if receipt.get("plan_sha256") != plan_digest(plan):
        raise ValueError("acceptance plan changed from baseline receipt")
    hashes = receipt.get("input_sha256")
    if not isinstance(hashes, dict):
        raise ValueError("baseline receipt has no input hashes")
    locked = plan.get("locked_inputs", [])
    validated: dict[str, str] = {}
    for name in locked:
        digest = hashes.get(name)
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError(
                f"baseline receipt missing valid locked input hash: {name}"
            )
        validated[name] = digest
    return validated


def locked_input_changes(
    root: Path, baseline: dict[str, str], current: dict[str, str] | None = None
) -> list[LockedInputChange]:
    changes: list[LockedInputChange] = []
    for name, original in baseline.items():
        try:
            digest: str | None = (
                current[name]
                if current is not None
                else fingerprint(root, [name])[name]
            )
        except (OSError, ValueError, RuntimeError):
            digest = None
        if digest != original:
            changes.append(
                {"path": name, "baseline_sha256": original, "current_sha256": digest}
            )
    return changes


def rejected_locked_inputs(plan: Plan, changes: list[LockedInputChange]) -> Receipt:
    return {
        "schema_version": 1,
        "status": "unknown",
        "plan_sha256": plan_digest(plan),
        "reason": "locked inputs changed or became unreadable since baseline",
        "locked_input_changes": changes,
        "checks": [],
    }


def verify(
    root: Path,
    plan: Plan,
    include_output: bool = False,
    baseline: dict[str, str] | None = None,
    cancellation: Cancellation | None = None,
) -> Receipt:
    baseline = baseline or {}
    cancellation = cancellation or Cancellation()
    try:
        before = fingerprint(root, plan["inputs"])
    except (OSError, ValueError, RuntimeError):
        changes = locked_input_changes(root, baseline)
        if changes:
            return rejected_locked_inputs(plan, changes)
        raise
    changes = locked_input_changes(root, baseline, before)
    if changes:
        return rejected_locked_inputs(plan, changes)
    locked_at_start = {name: before[name] for name in plan.get("locked_inputs", [])}
    results: list[CheckResult] = []
    integrity: Integrity = "unchanged"
    cleanup_failed = False
    for check in plan["checks"]:
        if (
            cancellation.signum is not None
            or integrity != "unchanged"
            or cleanup_failed
        ):
            results.append(
                {
                    "id": check["id"],
                    "requirements": check["requirements"],
                    "argv": check["argv"],
                    "status": "unknown",
                    "exit_code": None,
                    "reason": "interrupted"
                    if cancellation.signum is not None
                    else "prior process cleanup failed"
                    if cleanup_failed
                    else "declared inputs changed during verification",
                }
            )
            continue
        result = run_check(root, check, include_output, cancellation)
        results.append(result)
        cleanup_failed = result.get("cleanup") == "failed"
        try:
            current = fingerprint(root, plan["inputs"])
            if current != before:
                integrity = "changed"
                changes = locked_input_changes(root, locked_at_start, current)
        except (OSError, ValueError, RuntimeError):
            integrity = "unreadable"
            changes = locked_input_changes(root, locked_at_start)

    requirements: dict[str, RequirementResult] = {}
    status: Status
    for key, description in plan["requirements"].items():
        linked = [result for result in results if key in result["requirements"]]
        if any(result["status"] == "fail" for result in linked):
            status = "fail"
        elif (
            integrity != "unchanged"
            or not linked
            or any(result["status"] != "pass" for result in linked)
        ):
            status = "unknown"
        else:
            status = "pass"
        requirements[key] = {
            "description": description,
            "status": status,
            "checks": [result["id"] for result in linked],
        }
    statuses = {requirement["status"] for requirement in requirements.values()}
    status = (
        "fail" if "fail" in statuses else "unknown" if "unknown" in statuses else "pass"
    )
    return {
        "schema_version": 1,
        "status": status,
        "scope": "declared command exit results and optional output patterns; semantic adequacy requires review",
        "locked_inputs": plan.get("locked_inputs", []),
        "locked_input_changes": changes,
        "plan_sha256": plan_digest(plan),
        "input_sha256": before,
        "input_integrity": integrity,
        "requirements": requirements,
        "checks": results,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run approved acceptance checks and collect command evidence."
    )
    parser.add_argument(
        "--root", type=Path, required=True, help="authorized working directory"
    )
    parser.add_argument(
        "--plan", type=Path, required=True, help="reviewed JSON acceptance plan"
    )
    parser.add_argument(
        "--baseline-receipt",
        type=Path,
        help="original receipt; reject changed locked inputs and plan",
    )
    parser.add_argument(
        "--expect-plan-sha256",
        help="reject a modified acceptance plan before executing any commands",
    )
    parser.add_argument(
        "--include-output",
        action="store_true",
        help="include local output tails (may contain sensitive data)",
    )
    args = parser.parse_args()
    cancellation = Cancellation()
    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, cancellation.request)
    if sys.platform == "win32":
        signal.signal(signal.SIGBREAK, cancellation.request)
    try:
        root = args.root.resolve(strict=True)
        if not root.is_dir():
            raise ValueError("--root is not a directory")
        plan = read_plan(args.plan)
        if (
            args.expect_plan_sha256 is not None
            and plan_digest(plan) != args.expect_plan_sha256
        ):
            raise ValueError(
                "acceptance plan changed; restore the original plan before repair verification"
            )
        if (
            args.expect_plan_sha256
            and plan.get("locked_inputs")
            and args.baseline_receipt is None
        ):
            raise ValueError(
                "repair verification of locked inputs requires --baseline-receipt"
            )
        baseline = (
            read_baseline(args.baseline_receipt, plan)
            if args.baseline_receipt
            else None
        )
        receipt = verify(root, plan, args.include_output, baseline, cancellation)
    except (OSError, ValueError, RuntimeError) as exc:
        print(
            json.dumps(
                {"schema_version": 1, "status": "unknown", "reason": str(exc)}, indent=2
            )
        )
        return 2
    if cancellation.signum is not None:
        receipt["status"] = "unknown"
        receipt["reason"] = "interrupted"
        receipt["signal"] = cancellation.signum
    print(json.dumps(receipt, indent=2))
    if cancellation.signum is not None:
        return 128 + cancellation.signum
    return {"pass": 0, "fail": 1, "unknown": 2}[receipt["status"]]


if __name__ == "__main__":
    sys.exit(main())
