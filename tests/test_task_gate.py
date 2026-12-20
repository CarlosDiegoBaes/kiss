import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/verify-everything"


class TaskGateTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.root = self.base / "project"
        self.root.mkdir()
        self.source = self.root / "source.txt"
        self.source.write_text("correct", encoding="utf-8")
        self.test = self.root / "check.py"
        self.test.write_text(
            "from pathlib import Path\n"
            "Path('ran').touch()\n"
            "assert Path('source.txt').read_text() == 'correct'\n",
            encoding="utf-8",
        )
        self.plan = self.base / "plan.json"
        self.baseline = self.base / "baseline.json"
        self.receipt = self.base / "receipt.json"
        self.plan.write_text(json.dumps({
            "requirements": {"R1": "Source behavior is correct"},
            "inputs": ["source.txt", "check.py"],
            "locked_inputs": ["check.py"],
            "checks": [{"id": "behavior", "requirements": ["R1"],
                        "argv": [sys.executable, "check.py"]}],
        }), encoding="utf-8")
        run = subprocess.run(
            [sys.executable, str(SKILL / "verify.py"), "--root", str(self.root),
             "--plan", str(self.plan)], capture_output=True, text=True, timeout=20,
        )
        self.assertEqual(run.returncode, 0, run.stderr)
        self.baseline.write_text(run.stdout, encoding="utf-8")
        self.marker = self.root / "ran"
        self.marker.unlink()

    def gate(self, subject="Verify feature", receipt=None, **event_changes):
        event = {"hook_event_name": "TaskCompleted", "task_subject": subject,
                 "cwd": str(self.root)}
        event.update(event_changes)
        return subprocess.run(
            [sys.executable, str(SKILL / "task_gate.py"), "--root", str(self.root),
             "--task-subject", "Verify feature", "--plan", str(self.plan),
             "--baseline-receipt", str(self.baseline),
             "--receipt", str(receipt or self.receipt)],
            input=json.dumps(event), capture_output=True, text=True, timeout=20,
        )

    def test_pass_allows_completion_and_saves_evidence(self):
        result = self.gate()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertEqual(json.loads(self.receipt.read_text())["status"], "pass")
        self.assertTrue(self.marker.exists())

    def test_failure_blocks_completion_then_repair_passes(self):
        self.source.write_text("broken", encoding="utf-8")
        failure = self.gate()
        self.assertEqual(failure.returncode, 2)
        self.assertIn("behavior", failure.stderr)
        self.assertEqual(json.loads(self.receipt.read_text())["status"], "fail")
        self.source.write_text("correct", encoding="utf-8")
        self.assertEqual(self.gate().returncode, 0)
        self.assertEqual(json.loads(self.receipt.read_text())["status"], "pass")

    def test_unrelated_task_does_not_run_checks(self):
        self.assertEqual(self.gate(subject="Update README").returncode, 0)
        self.assertFalse(self.marker.exists())
        self.assertFalse(self.receipt.exists())

    def test_changed_locked_test_blocks_before_running(self):
        self.test.write_text("raise SystemExit(0)", encoding="utf-8")
        result = self.gate()
        self.assertEqual(result.returncode, 2)
        self.assertFalse(self.marker.exists())
        self.assertEqual(json.loads(self.receipt.read_text())["status"], "unknown")

    def test_changed_plan_blocks_before_running(self):
        changed = json.loads(self.plan.read_text())
        changed["checks"][0]["argv"] = [sys.executable, "-c", "pass"]
        self.plan.write_text(json.dumps(changed), encoding="utf-8")
        self.assertEqual(self.gate().returncode, 2)
        self.assertFalse(self.marker.exists())
        self.assertIn("plan changed", json.loads(self.receipt.read_text())["reason"])

    def test_invalid_event_and_wrong_project_block(self):
        for changes in ({"hook_event_name": "Stop"}, {"cwd": str(self.base)},
                        {"cwd": None}, {"task_subject": None}):
            with self.subTest(changes=changes):
                self.assertEqual(self.gate(**changes).returncode, 2)
                self.assertFalse(self.marker.exists())

    def test_baseline_cannot_be_overwritten(self):
        original = self.baseline.read_bytes()
        self.assertEqual(self.gate(receipt=self.baseline).returncode, 2)
        self.assertEqual(self.baseline.read_bytes(), original)
        self.assertFalse(self.marker.exists())

    def test_receipt_inside_project_is_rejected(self):
        self.assertEqual(self.gate(receipt=self.root / "receipt.json").returncode, 2)
        self.assertFalse(self.marker.exists())

    def test_missing_plan_cannot_leave_a_passing_receipt(self):
        self.assertEqual(self.gate().returncode, 0)
        self.plan.unlink()
        result = self.gate()
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(self.receipt.read_text())["status"], "unknown")
