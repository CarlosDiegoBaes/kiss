import argparse
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys


def block(reason: str) -> int:
    print(f"KISS verification blocked: {reason}", file=sys.stderr)
    return 2


def run_gate(args: argparse.Namespace, event: dict) -> int:
    if not isinstance(event, dict) or event.get("hook_event_name") != "TaskCompleted":
        return block("Expected a TaskCompleted event.")

    subject = event.get("task_subject")
    if not isinstance(subject, str) or not subject:
        return block("Task subject is missing.")
    if subject != args.task_subject:
        return 0

    try:
        root = args.root.resolve(strict=True)
        cwd_value = event.get("cwd")
        if not isinstance(cwd_value, str) or not cwd_value:
            return block("Task working directory is missing.")
        cwd = Path(cwd_value).resolve(strict=True)
        if not root.is_dir() or not cwd.is_relative_to(root):
            return block("The task is not in the approved project.")
        plan = args.plan.resolve()
        baseline = args.baseline_receipt.resolve()
        receipt_path = args.receipt.resolve()
        paths = (plan, baseline, receipt_path)
        if len(set(paths)) != len(paths) or any(p.is_relative_to(root) for p in paths):
            return block("Use distinct plan, baseline and receipt paths outside the project.")
        if receipt_path.exists() and any(p.exists() and receipt_path.samefile(p) for p in (plan, baseline)):
            return block("Receipt aliases the plan or baseline.")
        if not receipt_path.parent.is_dir():
            return block("Receipt directory does not exist.")

        receipt_path.write_text(json.dumps({"schema_version": 1, "status": "unknown",
                                           "reason": "Verification has not finished."}),
                                encoding="utf-8")
        import verify

        stdout = StringIO()
        original_argv = sys.argv
        try:
            sys.argv = [
                str(Path(verify.__file__)), "--root", str(root), "--plan", str(plan),
                "--baseline-receipt", str(baseline)
            ]
            with redirect_stdout(stdout):
                exit_code = verify.main()
        finally:
            sys.argv = original_argv

        receipt = json.loads(stdout.getvalue())
        if not isinstance(receipt, dict):
            return block("The runner did not return a receipt.")
        receipt_path.write_text(stdout.getvalue(), encoding="utf-8")
        if exit_code == 0 and receipt.get("status") == "pass":
            return 0
        checks = ", ".join(
            check["id"] for check in receipt.get("checks", []) if check.get("status") != "pass"
        )
        reason = receipt.get("reason") or checks or receipt.get("status", "unknown")
        return block(f"{reason}. Inspect {receipt_path}; keep the original checks intact.")
    except Exception as exc:
        return block(str(exc))


def main() -> int:
    parser = argparse.ArgumentParser(description="Gate an explicitly selected task on approved verification.")
    parser.add_argument("--task-subject", required=True)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--baseline-receipt", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args()
    try:
        event = json.load(sys.stdin)
    except (ValueError, OSError) as exc:
        return block(str(exc))
    return run_gate(args, event)


if __name__ == "__main__":
    sys.exit(main())
