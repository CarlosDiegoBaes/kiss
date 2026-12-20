import argparse
import io
import json
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import uuid
import zipfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".claude/skills/verify-everything"))
sys.path.insert(0, str(ROOT / "scripts"))
from check import validate
from verify import Cancellation, file_digest, nonempty_string, require_keys, run_check, unique_object, unique_strings


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)


def save(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def validate_plan(plan):
    require_keys(plan, {"target", "failure", "proposer", "evaluator", "cases", "locked_files",
                        "rounds", "repeats", "timeout_seconds"}, set(), "plan")
    target = plan["target"]
    if not isinstance(target, str) or not re.fullmatch(r"\.claude/skills/[a-z][a-z-]*/SKILL\.md", target):
        raise ValueError("Only one existing skill instruction may be proposed for editing.")
    if target.split("/")[2] in {"verify-everything", "test-the-test", "blind-review"}:
        raise ValueError("Verification and independent review skills are protected.")
    if not nonempty_string(plan["failure"]):
        raise ValueError("A concrete failure is required.")
    unique_strings(plan["locked_files"], "locked_files")
    for name in ("proposer", "evaluator"):
        argv = plan[name]
        if not isinstance(argv, list) or not argv or not all(nonempty_string(arg) for arg in argv):
            raise ValueError(f"{name} must be a nonempty argument array.")
    cases = plan["cases"]
    if not isinstance(cases, dict) or not cases:
        raise ValueError("At least one independent evaluation case is required.")
    for name, checks in cases.items():
        if not nonempty_string(name):
            raise ValueError("Invalid case identifier.")
        unique_strings(checks, name)
    for key, minimum, maximum in (("rounds", 1, 3), ("repeats", 3, 5), ("timeout_seconds", 1, 1800)):
        if type(plan[key]) is not int or not minimum <= plan[key] <= maximum:
            raise ValueError(f"{key} must be between {minimum} and {maximum}.")
    if 2 * len(cases) * plan["rounds"] * plan["repeats"] > 36:
        raise ValueError("At most 36 evaluator invocations are allowed per run.")


def snapshot(repo, commit, destination):
    resolved = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "--verify", "--end-of-options",
                                        f"{commit}^{{commit}}"], text=True).strip()
    archive = subprocess.check_output(["git", "-C", str(repo), "archive", "--format=zip", resolved,
                                       ".claude", "CLAUDE.md", "BELIEFS.md", "orchestration"])
    destination.mkdir()
    with zipfile.ZipFile(io.BytesIO(archive)) as source:
        for member in source.infolist():
            if (member.external_attr >> 16) & 0o170000 == 0o120000:
                raise ValueError("Symbolic links are not supported in snapshots.")
        source.extractall(destination)
    return resolved


def manifest(root):
    return {p.relative_to(root).as_posix(): file_digest(p) for p in root.rglob("*") if p.is_file()}


def invoke(command, request, folder, timeout, cancellation, guard):
    folder.mkdir()
    request_path = folder / "request.json"
    output_path = folder / "result.json"
    save(request_path, request)
    guard()
    receipt = run_check(folder, {"id": "adapter", "requirements": ["adapter"],
                        "argv": [*command, str(request_path), str(output_path)],
                        "timeout_seconds": timeout}, True, cancellation)
    save(folder / "command-receipt.json", receipt)
    guard()
    if receipt["status"] != "pass" or not output_path.is_file():
        raise ValueError("Adapter failed or produced no result; inspect its receipt.")
    if output_path.stat().st_size > 128 * 1024:
        raise ValueError("Adapter result exceeds the size limit.")
    return read_json(output_path)


def score(result, checks, folder):
    require_keys(result, {"checks", "interventions", "evidence"}, {"tokens", "seconds"}, "evaluation")
    if not isinstance(result["checks"], dict) or set(result["checks"]) != set(checks):
        raise ValueError("Evaluation did not report exactly the required criteria.")
    if not all(type(value) is bool for value in result["checks"].values()):
        raise ValueError("Unknown or malformed evaluation result.")
    if type(result["interventions"]) is not int or result["interventions"] < 0:
        raise ValueError("Invalid intervention count.")
    require_keys(result["evidence"], {"trace", "oracle"}, set(), "evidence")
    paths = []
    hashes = {}
    for kind, name in result["evidence"].items():
        if not nonempty_string(name) or Path(name).is_absolute():
            raise ValueError("Evidence must be a relative file path.")
        path = (folder / name).resolve(strict=True)
        if not path.is_relative_to(folder) or not path.is_file() or path.stat().st_size == 0:
            raise ValueError("Missing or invalid evidence file.")
        if path.name in {"request.json", "result.json", "command-receipt.json"}:
            raise ValueError("Adapter control files are not evaluation evidence.")
        paths.append(path)
        hashes[kind] = file_digest(path)
    if len(set(paths)) != 2:
        raise ValueError("Trace and oracle must be distinct files.")
    return {**result, "evidence_sha256": hashes}


def decide(pairs):
    if any(not all(candidate["checks"].values()) or
           candidate["interventions"] > baseline["interventions"] for baseline, candidate in pairs.values()):
        return "reject"
    repeated = False
    for case in {case for case, _ in pairs}:
        failures = None
        for (name, _), (baseline, candidate) in pairs.items():
            if name != case:
                continue
            fixed = {key for key, value in baseline["checks"].items() if not value and candidate["checks"][key]}
            failures = fixed if failures is None else failures & fixed
        if failures:
            repeated = True
    return "retain" if repeated else "tie"


def evolve(repo, commit, plan_path, out, cancellation):
    repo, plan_path, out = repo.resolve(), plan_path.resolve(), out.resolve()
    if out.is_relative_to(repo) or plan_path.is_relative_to(repo) or plan_path.is_relative_to(out):
        raise ValueError("Use plan and new output paths outside the source repository.")
    plan = read_json(plan_path)
    validate_plan(plan)
    locked = [plan_path, *(Path(p).resolve(strict=True) for p in plan["locked_files"])]
    if any(p.is_relative_to(repo) or p.is_relative_to(out) or not p.is_file() for p in locked):
        raise ValueError("Keep trusted evaluator files outside the source and output trees.")
    hashes = {p: file_digest(p) for p in locked}

    def guard():
        if cancellation.signum is not None or any(file_digest(p) != digest for p, digest in hashes.items()):
            raise ValueError("Interrupted or locked evaluator input changed.")

    out.mkdir(mode=0o700)
    report = {"status": "unknown", "rounds": [], "locked_sha256": {str(p): h for p, h in hashes.items()}}
    save(out / "report.json", report)
    try:
        baseline = out / "baseline"
        report["base_commit"] = snapshot(repo, commit, baseline)
        target = Path(plan["target"])
        if not (baseline / target).is_file():
            raise ValueError("Target does not exist in the pinned snapshot.")
        for number in range(1, plan["rounds"] + 1):
            guard()
            folder = out / f"round-{number}"
            folder.mkdir()
            before = manifest(baseline)
            current = (baseline / target).read_text(encoding="utf-8")
            proposal = invoke(plan["proposer"], {"target": plan["target"], "current_text": current,
                              "failure": plan["failure"], "previous_decisions": [r["decision"] for r in report["rounds"]]},
                              folder / "proposal", plan["timeout_seconds"], cancellation, guard)
            if manifest(baseline) != before:
                raise ValueError("Proposer modified the baseline.")
            require_keys(proposal, {"replacement", "rationale"}, set(), "proposal")
            if not all(nonempty_string(proposal[k]) for k in proposal) or len(proposal["replacement"].encode()) > 12000:
                raise ValueError("Invalid or oversized replacement.")
            if proposal["replacement"] == current:
                report["rounds"].append({"round": number, "decision": "tie", "reason": "unchanged proposal"})
                continue
            candidate = folder / "candidate"
            shutil.copytree(baseline, candidate)
            (candidate / target).write_text(proposal["replacement"], encoding="utf-8")
            after = manifest(candidate)
            if before.keys() != after.keys() or {p for p in before if before[p] != after[p]} != {target.as_posix()}:
                raise ValueError("Proposal changed more than the approved skill.")
            errors, _, _ = validate(candidate)
            if errors:
                report["rounds"].append({"round": number, "decision": "reject",
                                         "reason": "Invalid configuration", "errors": errors})
                save(out / "report.json", report)
                continue
            pairs = {}
            records = []
            for case, checks in plan["cases"].items():
                for repeat in range(plan["repeats"]):
                    results = {}
                    order = ("baseline", "candidate") if repeat % 2 == 0 else ("candidate", "baseline")
                    for version in order:
                        trial = folder / uuid.uuid4().hex
                        trial.mkdir()
                        config = trial / "config"
                        shutil.copytree(baseline if version == "baseline" else candidate, config)
                        frozen = manifest(config)
                        result = invoke(plan["evaluator"], {"config": str(config), "case": case, "repeat": repeat},
                                        trial / "evaluation", plan["timeout_seconds"], cancellation, guard)
                        if manifest(config) != frozen:
                            raise ValueError("Evaluator modified a configuration snapshot.")
                        result = score(result, checks, trial / "evaluation")
                        results[version] = result
                        records.append({"case": case, "repeat": repeat, "version": version,
                                        "receipt": trial.relative_to(out).as_posix(), "result": result})
                        save(folder / "trials.json", records)
                    pairs[case, repeat] = results["baseline"], results["candidate"]
            guard()
            if manifest(baseline) != before or manifest(candidate) != after:
                raise ValueError("Baseline or candidate changed during evaluation.")
            decision = decide(pairs)
            report["rounds"].append({"round": number, "decision": decision,
                                     "candidate": candidate.relative_to(out).as_posix(), "sha256": after[target.as_posix()]})
            if decision == "retain":
                baseline = candidate
            save(out / "report.json", report)
        guard()
        report["status"] = "complete"
        report["retained"] = baseline.relative_to(out).as_posix()
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        report["reason"] = str(error)
        report["status"] = "unknown"
    save(out / "report.json", report)
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    cancellation = Cancellation()
    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, cancellation.request)
    try:
        report = evolve(args.repo, args.commit, args.plan, args.out, cancellation)
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        report = {"status": "unknown", "reason": str(error)}
    print(json.dumps(report, indent=2))
    return 0 if report["status"] == "complete" else 2


if __name__ == "__main__":
    sys.exit(main())
