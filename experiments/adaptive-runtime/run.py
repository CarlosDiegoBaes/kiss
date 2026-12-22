import argparse
import json
import shutil
import subprocess
import tempfile
import time
from collections.abc import Callable
from dataclasses import asdict, dataclass
from decimal import ROUND_DOWN, Decimal, InvalidOperation
from pathlib import Path
from typing import Literal

from scheduler import (
    Case,
    Schedule,
    evaluate,
    greedy,
    local_search,
    make_case,
    validate,
)

Condition = Literal["plain", "restarts", "adaptive"]
CENT = Decimal("0.01")
SCHEMA = {
    "type": "object",
    "properties": {
        "sequences": {
            "type": "array",
            "items": {"type": "array", "items": {"type": "integer"}},
        }
    },
    "required": ["sequences"],
    "additionalProperties": False,
}


@dataclass(frozen=True)
class Reply:
    output: object
    cost: Decimal | None
    error: str | None = None


Propose = Callable[[str, Decimal, float, Path], Reply]


def usd(value: object) -> Decimal:
    if not isinstance(value, (str, int, float, Decimal)) or isinstance(value, bool):
        raise ValueError("Invalid dollar amount.")
    try:
        amount = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError("Invalid dollar amount.") from exc
    if not amount.is_finite() or amount < 0:
        raise ValueError("Invalid dollar amount.")
    return amount


def save(path: Path, content: object) -> None:
    path.write_text(json.dumps(content, indent=2) + "\n", encoding="utf-8")


def request(case: Case, baseline: Schedule) -> str:
    return (
        "Optimize this scheduling problem. Return sequences, an array of four ordered "
        "arrays of job IDs (one per machine, zero-indexed). Every job must appear exactly "
        "once. On each machine run the jobs in the submitted order, starting at time zero. "
        "For each job its completion time is max(previous completion, release) "
        "+ changeover (only if the previous job has a different family) "
        "+ durations[machine]. No setup for the first job. "
        "Minimize 4 * sum(weight * max(0, completion - due)) + maximum completion time "
        "+ total changeover time. Smaller is better. You may discover any solution method. "
        "Return only the structured schedule, not a claimed score. "
        "The existing valid schedule is a starting point, not a requirement.\n"
        + json.dumps(
            {
                "instance": case.data(),
                "baseline": {"sequences": baseline},
                "baseline_score": asdict(evaluate(case, {"sequences": baseline})),
            },
            separators=(",", ":"),
        )
    )


def command(executable: str, model: str, effort: str, cap: Decimal) -> list[str]:
    return [
        executable,
        "-p",
        "--safe-mode",
        "--model",
        model,
        "--effort",
        effort,
        "--output-format",
        "json",
        "--json-schema",
        json.dumps(SCHEMA),
        "--max-budget-usd",
        str(cap),
        "--tools",
        "",
        "--strict-mcp-config",
        "--mcp-config",
        '{"mcpServers":{}}',
        "--disallowedTools",
        "mcp__*",
        "--no-session-persistence",
        "--no-chrome",
        "Solve the scheduling instance supplied on stdin.",
    ]


def parse_reply(stdout: str, returncode: int) -> Reply:
    try:
        data = json.loads(stdout)
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON result.")
        cost = usd(data.get("total_cost_usd"))
    except (ValueError, TypeError):
        return Reply(None, None, "CLI did not report a readable, finite cost.")
    if returncode != 0 or data.get("is_error") is not False:
        return Reply(None, cost, "Claude Code returned an error.")
    if "structured_output" not in data:
        return Reply(None, cost)
    return Reply(data["structured_output"], cost)


def claude(executable: str, model: str, effort: str) -> Propose:
    def propose(prompt: str, cap: Decimal, timeout: float, folder: Path) -> Reply:
        args = command(executable, model, effort, cap)
        save(folder / "command.json", args)
        try:
            with tempfile.TemporaryDirectory(prefix="kiss-runtime-") as workspace:
                result = subprocess.run(
                    args,
                    input=prompt,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    capture_output=True,
                    cwd=workspace,
                    timeout=timeout,
                    check=False,
                )
        except subprocess.TimeoutExpired as exc:
            for name, value in (("stdout", exc.stdout), ("stderr", exc.stderr)):
                if value is not None:
                    (folder / f"{name}.txt").write_bytes(
                        value if isinstance(value, bytes) else value.encode("utf-8")
                    )
            return Reply(None, None, "CLI timed out; spend is unknown.")
        except OSError as exc:
            return Reply(None, None, f"CLI failed to start: {exc}")
        (folder / "stdout.txt").write_text(result.stdout, encoding="utf-8")
        (folder / "stderr.txt").write_text(result.stderr, encoding="utf-8")
        return parse_reply(result.stdout, result.returncode)

    return propose


def experiment(
    case: Case,
    condition: Condition,
    budget: Decimal,
    attempts: int,
    seconds: float,
    output: Path,
    propose: Propose,
    configuration: dict[str, object] | None = None,
) -> dict[str, object]:
    if condition not in ("plain", "restarts", "adaptive"):
        raise ValueError("Unknown condition.")
    if (
        not budget.is_finite()
        or budget < CENT
        or attempts < 1
        or not 0 < seconds < float("inf")
    ):
        raise ValueError("Positive budget, attempts and time are required.")
    output.mkdir(parents=True, exist_ok=False)
    if configuration is not None:
        save(output / "configuration.json", configuration)
    baseline = greedy(case)
    best = baseline
    baseline_score = evaluate(case, {"sequences": best}).objective
    best_score = baseline_score
    base_prompt = request(case, baseline)
    save(output / "instance.json", case.data())
    save(output / "baseline.json", {"sequences": baseline})
    spent = Decimal(0)
    records: list[dict[str, object]] = []
    stalls = 0
    failure: str | None = None
    stop = "attempt limit"
    unknown_cost = False
    run_error: str | None = None
    model_best: int | None = None
    started = time.monotonic()
    count = 1 if condition == "plain" else attempts
    for index in range(count):
        remaining = budget - spent
        left = seconds - (time.monotonic() - started)
        if remaining < CENT or left <= 0:
            stop = "budget or time exhausted"
            break
        cap = max(
            CENT, (remaining / (count - index)).quantize(CENT, rounding=ROUND_DOWN)
        )
        mode = "independent"
        prompt = base_prompt
        if condition == "adaptive" and index:
            if failure is not None:
                mode = "repair"
                prompt += "\nThe previous submission was invalid: " + failure
            elif stalls == 0:
                mode = "refine"
                prompt += (
                    "\nImprove the best measured candidate, if possible: "
                    + json.dumps(
                        {
                            "sequences": best,
                            "score": asdict(evaluate(case, {"sequences": best})),
                        }
                    )
                )
            else:
                mode = "diverge"
                prompt += (
                    "\nSeek a substantially different schedule from the starting point."
                )
        folder = output / f"attempt-{index + 1:02d}"
        folder.mkdir()
        (folder / "prompt.txt").write_text(prompt, encoding="utf-8")
        before = time.monotonic()
        reply = propose(prompt, cap, left, folder)
        record: dict[str, object] = {
            "attempt": index + 1,
            "mode": mode,
            "cap_usd": str(cap),
            "cost_usd": None if reply.cost is None else str(reply.cost),
            "seconds": round(time.monotonic() - before, 3),
            "accepted": False,
        }
        records.append(record)
        if reply.cost is None:
            unknown_cost = True
            stop = run_error = reply.error or "unknown spend"
        else:
            spent += reply.cost
            if reply.error:
                stop = run_error = reply.error
            else:
                save(folder / "candidate.json", reply.output)
                try:
                    schedule = validate(case, reply.output)
                    measured = evaluate(case, reply.output)
                    record["score"] = asdict(measured)
                    model_best = (
                        measured.objective
                        if model_best is None
                        else min(model_best, measured.objective)
                    )
                    failure = None
                    if measured.objective < best_score:
                        best, best_score = schedule, measured.objective
                        record["accepted"] = True
                        stalls = 0
                    else:
                        stalls += 1
                except ValueError as exc:
                    failure = str(exc)
                    record["invalid"] = failure
                    stalls += 1
        if reply.error is not None:
            record["error"] = reply.error
        record["incumbent_objective"] = best_score
        save(folder / "receipt.json", record)
        save(output / "best.json", {"sequences": best})
        if reply.cost is None or reply.error:
            break
        if spent >= budget:
            stop = "estimated budget reached"
            break
        if condition == "adaptive" and stalls >= 2:
            stop = "two consecutive non-improvements"
            break
    summary: dict[str, object] = {
        "condition": condition,
        "baseline_objective": baseline_score,
        "best_objective": best_score,
        "best_model_objective": model_best,
        "run_error": run_error,
        "known_cost_usd": str(spent),
        "cost_complete": not unknown_cost,
        "seconds": round(time.monotonic() - started, 3),
        "budget_usd": str(budget),
        "budget_overrun": spent > budget,
        "stop": stop,
        "attempts": records,
    }
    save(output / "best.json", {"sequences": best})
    save(output / "summary.json", summary)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Opt-in KISS scheduling experiment.")
    parser.add_argument(
        "--condition", choices=("plain", "restarts", "adaptive"), required=True
    )
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=20261222)
    parser.add_argument("--budget", type=str, default="1.00")
    parser.add_argument("--attempts", type=int, default=4)
    parser.add_argument("--seconds", type=float, default=300)
    parser.add_argument("--model", default="claude-opus-5-6")
    parser.add_argument(
        "--effort", choices=("low", "medium", "high", "xhigh"), default="medium"
    )
    engine = parser.add_mutually_exclusive_group(required=True)
    engine.add_argument("--live", action="store_true")
    engine.add_argument("--demo", action="store_true")
    args = parser.parse_args()
    try:
        budget = usd(args.budget)
        if args.output.exists():
            parser.error("Output must be a new directory.")
        if budget < CENT or args.attempts < 1 or not 0 < args.seconds < float("inf"):
            parser.error("Positive budget, attempts and finite time are required.")
        case = make_case(args.seed)
        if args.live:
            executable = shutil.which("claude")
            if executable is None:
                parser.error(
                    "Claude Code not found; install and authenticate it separately."
                )
            version = subprocess.run(
                [executable, "--version"],
                capture_output=True,
                text=True,
                timeout=10,
                check=True,
            ).stdout.strip()
            propose = claude(executable, args.model, args.effort)
        else:
            version = "deterministic local-search demo; no model calls"

            def propose(
                prompt: str, cap: Decimal, timeout: float, folder: Path
            ) -> Reply:
                return Reply({"sequences": local_search(case, 1000)}, Decimal(0))

        output = args.output.resolve()
        configuration: dict[str, object] = {
            "engine": "claude" if args.live else "demo",
            "version": version,
            "model_requested": args.model if args.live else None,
            "effort_requested": args.effort if args.live else None,
            "tool_profile": "data-only",
            "seed": args.seed,
            "max_attempts": args.attempts,
            "max_seconds": args.seconds,
            "reference_objective": evaluate(
                case, {"sequences": local_search(case)}
            ).objective,
        }
        summary = experiment(
            case,
            args.condition,
            budget,
            args.attempts,
            args.seconds,
            output,
            propose,
            configuration,
        )
        print(json.dumps(summary, indent=2))
        if summary["run_error"] is not None:
            raise SystemExit(1)
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"Experiment failed: {exc}\n")


if __name__ == "__main__":
    main()
