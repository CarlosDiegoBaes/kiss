import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

RUNNER = Path(__file__).resolve().parents[1] / ".claude/skills/verify-everything/verify.py"


class VerificationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.source = self.root / "source.txt"
        self.source.write_text("correct", encoding="utf-8")
        self.plan_path = self.root / "plan.json"
        self.plan = {
            "requirements": {"R1": "source contains correct behavior"},
            "inputs": ["source.txt"],
            "checks": [self.check("observable", "assert open('source.txt').read() == 'correct'")],
        }

    def check(self, check_id, program, requirements=None, **extra):
        return {
            "id": check_id, "requirements": requirements or ["R1"],
            "argv": [sys.executable, "-c", program], **extra,
        }

    def run_plan(self, include_output=False, raw=None, expect_plan_sha256=None):
        self.plan_path.write_text(raw if raw is not None else json.dumps(self.plan), encoding="utf-8")
        command = [sys.executable, str(RUNNER), "--root", str(self.root), "--plan", str(self.plan_path)]
        if include_output:
            command.append("--include-output")
        if expect_plan_sha256 is not None:
            command.extend(["--expect-plan-sha256", expect_plan_sha256])
        process = subprocess.run(command, capture_output=True, text=True, timeout=15)
        self.assertEqual(process.stderr, "")
        return process.returncode, json.loads(process.stdout)

    def test_observable_assertion_passes_and_receipt_identifies_candidate(self):
        code, receipt = self.run_plan()
        self.assertEqual(code, 0)
        self.assertEqual(receipt["status"], "pass")
        self.assertEqual(receipt["requirements"]["R1"]["status"], "pass")
        self.assertEqual(receipt["input_sha256"]["source.txt"], hashlib.sha256(b"correct").hexdigest())
        self.assertEqual(receipt["input_integrity"], "unchanged")
        self.assertEqual(receipt["checks"][0]["exit_code"], 0)

    def test_same_test_detects_intentionally_broken_behavior(self):
        self.source.write_text("broken", encoding="utf-8")
        code, receipt = self.run_plan(include_output=True)
        self.assertEqual(code, 1)
        self.assertEqual(receipt["status"], "fail")
        self.assertEqual(receipt["requirements"]["R1"]["status"], "fail")
        self.assertIn("AssertionError", receipt["checks"][0]["stderr"]["tail"])
        self.source.write_text("correct", encoding="utf-8")
        self.assertEqual(self.run_plan()[0], 0)

    def test_unlinked_requirement_is_unknown_even_when_other_check_passes(self):
        self.plan["requirements"]["R2"] = "real integration works"
        code, receipt = self.run_plan()
        self.assertEqual(code, 2)
        self.assertEqual(receipt["requirements"]["R1"]["status"], "pass")
        self.assertEqual(receipt["requirements"]["R2"]["status"], "unknown")

    def test_empty_check_list_cannot_pass(self):
        self.plan["checks"] = []
        code, receipt = self.run_plan()
        self.assertEqual(code, 2)
        self.assertEqual(receipt["requirements"]["R1"]["status"], "unknown")

    def test_second_failed_check_cannot_be_masked_by_first_success(self):
        self.plan["checks"].append(self.check("negative", "raise SystemExit(7)"))
        code, receipt = self.run_plan()
        self.assertEqual(code, 1)
        self.assertEqual([check["status"] for check in receipt["checks"]], ["pass", "fail"])
        self.assertEqual(receipt["checks"][1]["exit_code"], 7)

    def test_missing_executable_and_timeout_are_unknown(self):
        self.plan["checks"] = [
            {"id": "missing", "requirements": ["R1"], "argv": [str(self.root / "not-installed")]},
            self.check("timeout", "import time; time.sleep(5)", timeout_seconds=1),
        ]
        code, receipt = self.run_plan()
        self.assertEqual(code, 2)
        self.assertEqual([check["status"] for check in receipt["checks"]], ["unknown", "unknown"])
        self.assertEqual(receipt["checks"][1]["reason"], "timeout")

    def test_input_mutation_invalidates_earlier_pass_and_skips_later_commands(self):
        self.plan["checks"].extend([
            self.check("mutator", "open('source.txt', 'w').write('changed')"),
            self.check("must-not-run", "open('unexpected.txt', 'w').write('oops')"),
        ])
        code, receipt = self.run_plan()
        self.assertEqual(code, 2)
        self.assertEqual(receipt["input_integrity"], "changed")
        self.assertEqual(receipt["requirements"]["R1"]["status"], "unknown")
        self.assertEqual(receipt["checks"][2]["status"], "unknown")
        self.assertFalse((self.root / "unexpected.txt").exists())

    def test_deleted_input_invalidates_evidence(self):
        self.plan["checks"].append(self.check("delete", "import pathlib; pathlib.Path('source.txt').unlink()"))
        code, receipt = self.run_plan()
        self.assertEqual(code, 2)
        self.assertEqual(receipt["input_integrity"], "unreadable")

    def test_invalid_plan_never_runs_earlier_valid_command(self):
        self.plan["checks"] = [
            self.check("write", "open('unexpected.txt','w').write('oops')"),
            self.check("bad-link", "pass", requirements=["NONEXISTENT"]),
        ]
        code, receipt = self.run_plan()
        self.assertEqual(code, 2)
        self.assertIn("unknown requirement", receipt["reason"])
        self.assertFalse((self.root / "unexpected.txt").exists())

    def test_duplicate_ids_and_json_keys_rejected(self):
        self.plan["checks"].append(self.plan["checks"][0])
        self.assertIn("duplicate ID", self.run_plan()[1]["reason"])
        code, receipt = self.run_plan(raw='{"checks": [], "checks": []}')
        self.assertEqual(code, 2)
        self.assertIn("duplicate JSON key", receipt["reason"])

    def test_outside_root_file_is_rejected(self):
        self.plan["inputs"] = [str(RUNNER)]
        code, receipt = self.run_plan()
        self.assertEqual(code, 2)
        self.assertIn("inside --root", receipt["reason"])

    def test_invalid_timeout_and_empty_argv_rejected(self):
        self.plan["checks"][0]["timeout_seconds"] = True
        self.assertIn("timeout_seconds", self.run_plan()[1]["reason"])
        del self.plan["checks"][0]["timeout_seconds"]
        self.plan["checks"][0]["argv"] = []
        self.assertIn("argv", self.run_plan()[1]["reason"])

    def test_argument_metacharacters_are_not_interpreted_by_shell(self):
        self.plan["checks"][0]["argv"] = [
            sys.executable, "-c", "import sys; assert sys.argv[1] == 'a; b'", "a; b"
        ]
        self.assertEqual(self.run_plan()[0], 0)

    def test_repair_runs_reject_changed_acceptance_plan_before_execution(self):
        code, receipt = self.run_plan()
        self.assertEqual(code, 0)
        original_digest = receipt["plan_sha256"]
        self.source.write_text("broken", encoding="utf-8")
        code, receipt = self.run_plan(expect_plan_sha256=original_digest)
        self.assertEqual(code, 1)
        self.plan["checks"][0]["argv"] = [
            sys.executable, "-c", "open('unexpected.txt', 'w').write('oops')"
        ]
        code, receipt = self.run_plan(expect_plan_sha256=original_digest)
        self.assertEqual(code, 2)
        self.assertIn("acceptance plan changed", receipt["reason"])
        self.assertFalse((self.root / "unexpected.txt").exists())

    def test_output_is_hashed_and_tails_are_opt_in_and_bounded(self):
        self.plan["checks"] = [self.check("output", "import sys; sys.stdout.buffer.write(b'x' * 6000 + bytes([10]))")]
        _, receipt = self.run_plan()
        output = receipt["checks"][0]["stdout"]
        self.assertEqual(output["sha256"], hashlib.sha256(b"x" * 6000 + b"\n").hexdigest())
        self.assertEqual(output["bytes"], 6001)
        self.assertNotIn("tail", output)
        _, receipt = self.run_plan(include_output=True)
        output = receipt["checks"][0]["stdout"]
        self.assertTrue(output["truncated"])
        self.assertEqual(len(output["tail"]), 4000)


if __name__ == "__main__":
    unittest.main()
