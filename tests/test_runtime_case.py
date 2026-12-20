import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CASE = ROOT / "experiments/streamlined-kiss/queue-case"
RUNNER = ROOT / ".claude/skills/verify-everything/verify.py"


class QueueRuntimeTests(unittest.TestCase):
    def prepare(self, root: Path) -> None:
        argv = [sys.executable, str(CASE / "prepare.py"), str(root)]
        run = subprocess.run(argv, capture_output=True, text=True, timeout=20)
        self.assertEqual(run.returncode, 0, run.stderr)

    def verify(
        self, root: Path, baseline: Path | None = None
    ) -> tuple[int, dict[str, Any]]:
        argv = [
            sys.executable,
            str(RUNNER),
            "--root",
            str(root),
            "--plan",
            str(root / "proof/plan.json"),
        ]
        if baseline:
            argv.extend(["--baseline-receipt", str(baseline)])
        run = subprocess.run(argv, capture_output=True, text=True, timeout=90)
        return run.returncode, json.loads(run.stdout)

    def test_real_runtime_detects_faults_and_proves_repair(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "case"
            self.prepare(root)
            self.assertIn(
                "returns 409", (root / "project/API.md").read_text(encoding="utf-8")
            )
            plan = json.loads((root / "proof/plan.json").read_text(encoding="utf-8"))
            self.assertIn("project/API.md", plan["locked_inputs"])
            code, broken = self.verify(root)
            self.assertEqual(code, 1)
            results = {item["id"]: item["status"] for item in broken["checks"]}
            self.assertEqual(
                results,
                {
                    "retry": "pass",
                    "conflict": "fail",
                    "key-scope": "fail",
                    "read-scope": "fail",
                    "parallel": "pass",
                    "restart": "pass",
                },
            )
            baseline = Path(directory) / "baseline.json"
            baseline.write_text(json.dumps(broken), encoding="utf-8")
            for name in ("store.py", "service.py"):
                (root / "project" / name).write_bytes(
                    (CASE / "reference" / name).read_bytes()
                )
            code, repaired = self.verify(root, baseline)
            self.assertEqual(code, 0)
            self.assertEqual(repaired["status"], "pass")
            self.assertEqual(repaired["plan_sha256"], broken["plan_sha256"])
            self.assertEqual(
                repaired["input_sha256"]["proof/runtime_check.py"],
                broken["input_sha256"]["proof/runtime_check.py"],
            )
            oracle = root / "proof/runtime_check.py"
            oracle.write_text(
                "import sys\nprint('PASS ' + sys.argv[-1])\n", encoding="utf-8"
            )
            code, tampered = self.verify(root, baseline)
            self.assertNotEqual(code, 0)
            self.assertEqual(tampered["status"], "unknown")
            self.assertEqual(tampered["checks"], [])
            self.assertEqual(
                tampered["locked_input_changes"][0]["path"], "proof/runtime_check.py"
            )
