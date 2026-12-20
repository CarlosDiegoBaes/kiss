import hashlib
import json
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from typing import Any

RUNNER = (
    Path(__file__).resolve().parents[1] / ".claude/skills/verify-everything/verify.py"
)


class VerificationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.source = self.root / "source.txt"
        self.source.write_text("correct", encoding="utf-8")
        self.plan_path = self.root / "plan.json"
        self.plan: dict[str, Any] = {
            "requirements": {"R1": "source contains correct behavior"},
            "inputs": ["source.txt"],
            "checks": [
                self.check(
                    "observable", "assert open('source.txt').read() == 'correct'"
                )
            ],
        }

    def check(
        self,
        check_id: str,
        program: str,
        requirements: list[str] | None = None,
        **extra: str | int,
    ) -> dict[str, Any]:
        return {
            "id": check_id,
            "requirements": requirements or ["R1"],
            "argv": [sys.executable, "-c", program],
            **extra,
        }

    def run_plan(
        self,
        include_output: bool = False,
        raw: str | None = None,
        expect_plan_sha256: str | None = None,
        baseline_receipt: Path | None = None,
    ) -> tuple[int, dict[str, Any]]:
        self.plan_path.write_text(
            raw if raw is not None else json.dumps(self.plan), encoding="utf-8"
        )
        command = [
            sys.executable,
            str(RUNNER),
            "--root",
            str(self.root),
            "--plan",
            str(self.plan_path),
        ]
        if include_output:
            command.append("--include-output")
        if expect_plan_sha256 is not None:
            command.extend(["--expect-plan-sha256", expect_plan_sha256])
        if baseline_receipt is not None:
            command.extend(["--baseline-receipt", str(baseline_receipt)])
        process = subprocess.run(command, capture_output=True, text=True, timeout=30)
        self.assertEqual(process.stderr, "")
        return process.returncode, json.loads(process.stdout)

    def test_observable_assertion_passes_and_receipt_identifies_candidate(self) -> None:
        code, receipt = self.run_plan()
        self.assertEqual(code, 0)
        self.assertEqual(receipt["status"], "pass")
        self.assertEqual(receipt["requirements"]["R1"]["status"], "pass")
        self.assertEqual(
            receipt["input_sha256"]["source.txt"],
            hashlib.sha256(b"correct").hexdigest(),
        )
        self.assertEqual(receipt["input_integrity"], "unchanged")
        self.assertEqual(receipt["checks"][0]["exit_code"], 0)

    def test_receipt_keeps_canonical_plan_digest_with_optional_fields(self) -> None:
        self.plan["locked_inputs"] = ["source.txt"]
        self.plan["checks"][0].update(timeout_seconds=10, must_not_match="forbidden")
        expected = hashlib.sha256(
            json.dumps(self.plan, sort_keys=True).encode()
        ).hexdigest()
        code, receipt = self.run_plan()
        self.assertEqual(code, 0)
        self.assertEqual(receipt["plan_sha256"], expected)
        self.assertEqual(receipt["locked_inputs"], ["source.txt"])
        self.assertEqual(
            receipt["checks"][0]["output_patterns"],
            [
                {"field": "must_not_match", "pattern": "forbidden", "status": "pass"},
            ],
        )

    def test_same_test_detects_intentionally_broken_behavior(self) -> None:
        self.source.write_text("broken", encoding="utf-8")
        code, receipt = self.run_plan(include_output=True)
        self.assertEqual(code, 1)
        self.assertEqual(receipt["status"], "fail")
        self.assertEqual(receipt["requirements"]["R1"]["status"], "fail")
        self.assertIn("AssertionError", receipt["checks"][0]["stderr"]["tail"])
        self.source.write_text("correct", encoding="utf-8")
        self.assertEqual(self.run_plan()[0], 0)

    def test_unlinked_requirement_is_unknown_even_when_other_check_passes(self) -> None:
        self.plan["requirements"]["R2"] = "real integration works"
        code, receipt = self.run_plan()
        self.assertEqual(code, 2)
        self.assertEqual(receipt["requirements"]["R1"]["status"], "pass")
        self.assertEqual(receipt["requirements"]["R2"]["status"], "unknown")

    def test_empty_check_list_cannot_pass(self) -> None:
        self.plan["checks"] = []
        code, receipt = self.run_plan()
        self.assertEqual(code, 2)
        self.assertEqual(receipt["requirements"]["R1"]["status"], "unknown")

    def test_second_failed_check_cannot_be_masked_by_first_success(self) -> None:
        self.plan["checks"].append(self.check("negative", "raise SystemExit(7)"))
        code, receipt = self.run_plan()
        self.assertEqual(code, 1)
        self.assertEqual(
            [check["status"] for check in receipt["checks"]], ["pass", "fail"]
        )
        self.assertEqual(receipt["checks"][1]["exit_code"], 7)

    def test_missing_executable_and_timeout_are_unknown(self) -> None:
        self.plan["checks"] = [
            {
                "id": "missing",
                "requirements": ["R1"],
                "argv": [str(self.root / "not-installed")],
            },
            self.check("timeout", "import time; time.sleep(5)", timeout_seconds=1),
        ]
        code, receipt = self.run_plan()
        self.assertEqual(code, 2)
        self.assertEqual(
            [check["status"] for check in receipt["checks"]], ["unknown", "unknown"]
        )
        self.assertEqual(receipt["checks"][1]["reason"], "timeout")

    def test_input_mutation_invalidates_earlier_pass_and_skips_later_commands(
        self,
    ) -> None:
        self.plan["checks"].extend(
            [
                self.check("mutator", "open('source.txt', 'w').write('changed')"),
                self.check("must-not-run", "open('unexpected.txt', 'w').write('oops')"),
            ]
        )
        code, receipt = self.run_plan()
        self.assertEqual(code, 2)
        self.assertEqual(receipt["input_integrity"], "changed")
        self.assertEqual(receipt["requirements"]["R1"]["status"], "unknown")
        self.assertEqual(receipt["checks"][2]["status"], "unknown")
        self.assertFalse((self.root / "unexpected.txt").exists())

    def test_deleted_input_invalidates_evidence(self) -> None:
        self.plan["checks"].append(
            self.check("delete", "import pathlib; pathlib.Path('source.txt').unlink()")
        )
        code, receipt = self.run_plan()
        self.assertEqual(code, 2)
        self.assertEqual(receipt["input_integrity"], "unreadable")

    def test_invalid_plan_never_runs_earlier_valid_command(self) -> None:
        self.plan["checks"] = [
            self.check("write", "open('unexpected.txt','w').write('oops')"),
            self.check("bad-link", "pass", requirements=["NONEXISTENT"]),
        ]
        code, receipt = self.run_plan()
        self.assertEqual(code, 2)
        self.assertIn("unknown requirement", receipt["reason"])
        self.assertFalse((self.root / "unexpected.txt").exists())

    def test_duplicate_ids_and_json_keys_rejected(self) -> None:
        self.plan["checks"].append(self.plan["checks"][0])
        self.assertIn("duplicate ID", self.run_plan()[1]["reason"])
        code, receipt = self.run_plan(raw='{"checks": [], "checks": []}')
        self.assertEqual(code, 2)
        self.assertIn("duplicate JSON key", receipt["reason"])

    def test_outside_root_file_is_rejected(self) -> None:
        self.plan["inputs"] = [str(RUNNER)]
        code, receipt = self.run_plan()
        self.assertEqual(code, 2)
        self.assertIn("inside --root", receipt["reason"])

    def test_invalid_timeout_and_empty_argv_rejected(self) -> None:
        self.plan["checks"][0]["timeout_seconds"] = True
        self.assertIn("timeout_seconds", self.run_plan()[1]["reason"])
        del self.plan["checks"][0]["timeout_seconds"]
        self.plan["checks"][0]["argv"] = []
        self.assertIn("argv", self.run_plan()[1]["reason"])

    def test_argument_metacharacters_are_not_interpreted_by_shell(self) -> None:
        self.plan["checks"][0]["argv"] = [
            sys.executable,
            "-c",
            "import sys; assert sys.argv[1] == 'a; b'",
            "a; b",
        ]
        self.assertEqual(self.run_plan()[0], 0)

    def test_repair_runs_reject_changed_acceptance_plan_before_execution(self) -> None:
        code, receipt = self.run_plan()
        self.assertEqual(code, 0)
        original_digest = receipt["plan_sha256"]
        self.source.write_text("broken", encoding="utf-8")
        code, receipt = self.run_plan(expect_plan_sha256=original_digest)
        self.assertEqual(code, 1)
        self.plan["checks"][0]["argv"] = [
            sys.executable,
            "-c",
            "open('unexpected.txt', 'w').write('oops')",
        ]
        code, receipt = self.run_plan(expect_plan_sha256=original_digest)
        self.assertEqual(code, 2)
        self.assertIn("acceptance plan changed", receipt["reason"])
        self.assertFalse((self.root / "unexpected.txt").exists())

    def configure_unittest(self, source: str) -> Path:
        test = self.root / "test_example.py"
        test.write_text(source, encoding="utf-8")
        self.plan["inputs"].append("test_example.py")
        self.plan["checks"] = [
            {
                "id": "suite",
                "requirements": ["R1"],
                "argv": [sys.executable, "-m", "unittest", "discover", "-v"],
                "must_match": r"Ran [1-9][0-9]* tests?",
                "must_not_match": r"skipped",
            }
        ]
        return test

    def test_skipped_only_suite_fails_despite_exit_zero(self) -> None:
        self.configure_unittest(
            "import unittest\nclass Example(unittest.TestCase):\n @unittest.skip('broken')\n def test_example(self): pass\n"
        )
        code, receipt = self.run_plan()
        self.assertEqual(code, 1)
        result = receipt["checks"][0]
        self.assertEqual(result["exit_code"], 0)
        self.assertEqual(result["status"], "fail")
        self.assertEqual(
            [pattern["status"] for pattern in result["output_patterns"]],
            ["pass", "fail"],
        )

    def test_empty_suite_fails_despite_exit_zero(self) -> None:
        self.configure_unittest("import unittest\n")
        self.plan["checks"][0]["argv"] = [
            sys.executable,
            "-c",
            "import unittest; unittest.TextTestRunner().run(unittest.TestSuite())",
        ]
        code, receipt = self.run_plan()
        self.assertEqual(code, 1)
        self.assertEqual(receipt["checks"][0]["exit_code"], 0)
        self.assertEqual(receipt["checks"][0]["output_patterns"][0]["status"], "fail")

    def test_real_unittest_suite_passes_patterns_on_stderr(self) -> None:
        self.configure_unittest(
            "import unittest\nclass Example(unittest.TestCase):\n def test_example(self): self.assertEqual(2+2,4)\n"
        )
        code, receipt = self.run_plan()
        self.assertEqual(code, 0)
        self.assertEqual(
            [pattern["status"] for pattern in receipt["checks"][0]["output_patterns"]],
            ["pass", "pass"],
        )

    def test_output_patterns_scan_beyond_receipt_tail(self) -> None:
        self.plan["checks"] = [
            self.check(
                "output", "print('required'); print('x'*6000)", must_match="required"
            )
        ]
        code, receipt = self.run_plan(include_output=True)
        self.assertEqual(code, 0)
        self.assertNotIn("required", receipt["checks"][0]["stdout"]["tail"])

    def test_output_pattern_scan_limit_cannot_yield_false_pass(self) -> None:
        self.plan["checks"] = [
            self.check(
                "output", "print('x' * (8*1024*1024+1))", must_not_match="forbidden"
            )
        ]
        code, receipt = self.run_plan()
        self.assertEqual(code, 2)
        self.assertEqual(
            receipt["checks"][0]["output_patterns"][0]["status"], "unknown"
        )

    def test_invalid_pattern_rejected_before_any_check_runs(self) -> None:
        self.plan["checks"] = [
            self.check("write", "open('unexpected.txt','w').write('oops')"),
            self.check("invalid", "pass", must_match="["),
        ]
        code, receipt = self.run_plan()
        self.assertEqual(code, 2)
        self.assertIn("invalid must_match", receipt["reason"])
        self.assertFalse((self.root / "unexpected.txt").exists())

    def locked_baseline(self) -> tuple[Path, Path, dict[str, Any]]:
        test = self.root / "test_example.py"
        test.write_text(
            "import unittest\nclass Example(unittest.TestCase):\n def test_source(self):\n  self.assertEqual(open('source.txt').read(), 'correct')\n",
            encoding="utf-8",
        )
        self.plan["inputs"].append("test_example.py")
        self.plan["locked_inputs"] = ["test_example.py"]
        self.plan["checks"] = [
            {
                "id": "suite",
                "requirements": ["R1"],
                "argv": [sys.executable, "-m", "unittest", "discover"],
                "must_match": r"Ran [1-9]",
                "must_not_match": "skipped",
            }
        ]
        self.source.write_text("broken", encoding="utf-8")
        code, receipt = self.run_plan()
        self.assertEqual(code, 1)
        baseline = self.root / "baseline.json"
        baseline.write_text(json.dumps(receipt), encoding="utf-8")
        return test, baseline, receipt

    def test_locked_test_detects_weakening_but_allows_implementation_repair(
        self,
    ) -> None:
        test, baseline, first = self.locked_baseline()
        original = test.read_text()
        test.write_text(
            original.replace(
                "self.assertEqual(open('source.txt').read(), 'correct')",
                "self.assertTrue(True)",
            )
        )
        code, receipt = self.run_plan(baseline_receipt=baseline)
        self.assertEqual(code, 2)
        self.assertEqual(receipt["checks"], [])
        self.assertEqual(receipt["locked_input_changes"][0]["path"], "test_example.py")
        self.assertEqual(
            receipt["locked_input_changes"][0]["baseline_sha256"],
            first["input_sha256"]["test_example.py"],
        )
        self.assertNotEqual(
            receipt["locked_input_changes"][0]["current_sha256"],
            first["input_sha256"]["test_example.py"],
        )
        test.write_text(original)
        self.source.write_text("correct", encoding="utf-8")
        self.assertEqual(self.run_plan(baseline_receipt=baseline)[0], 0)

    def test_deleted_locked_test_is_reported_before_commands(self) -> None:
        test, baseline, _ = self.locked_baseline()
        test.unlink()
        code, receipt = self.run_plan(baseline_receipt=baseline)
        self.assertEqual(code, 2)
        self.assertEqual(receipt["locked_input_changes"][0]["path"], "test_example.py")
        self.assertIsNone(receipt["locked_input_changes"][0]["current_sha256"])
        self.assertEqual(receipt["checks"], [])

    def test_repair_with_locked_inputs_requires_original_receipt(self) -> None:
        _, baseline, first = self.locked_baseline()
        code, receipt = self.run_plan(expect_plan_sha256=first["plan_sha256"])
        self.assertEqual(code, 2)
        self.assertIn("--baseline-receipt", receipt["reason"])
        self.plan["checks"][0]["must_match"] = "anything"
        code, receipt = self.run_plan(baseline_receipt=baseline)
        self.assertEqual(code, 2)
        self.assertIn("acceptance plan changed", receipt["reason"])

    def test_locked_input_changed_during_first_run_is_reported(self) -> None:
        self.plan["locked_inputs"] = ["source.txt"]
        self.plan["checks"] = [
            self.check("mutator", "open('source.txt','w').write('weakened')")
        ]
        code, receipt = self.run_plan()
        self.assertEqual(code, 2)
        self.assertEqual(receipt["input_integrity"], "changed")
        self.assertEqual(receipt["locked_input_changes"][0]["path"], "source.txt")

    def test_incomplete_baseline_receipt_cannot_unlock_tests(self) -> None:
        _, baseline, first = self.locked_baseline()
        del first["input_sha256"]["test_example.py"]
        baseline.write_text(json.dumps(first), encoding="utf-8")
        code, receipt = self.run_plan(baseline_receipt=baseline)
        self.assertEqual(code, 2)
        self.assertIn("missing valid locked input hash", receipt["reason"])

    def test_locked_inputs_must_be_declared(self) -> None:
        self.plan["locked_inputs"] = ["not-in-plan.py"]
        code, receipt = self.run_plan()
        self.assertEqual(code, 2)
        self.assertIn("exact subset", receipt["reason"])

    def test_timeout_terminates_child_and_grandchild_before_later_check(self) -> None:
        leaf = "import pathlib,time; pathlib.Path('grandchild.ready').touch(); time.sleep(4); pathlib.Path('survived').touch()"
        child = f"import subprocess,sys,time,pathlib; subprocess.Popen([sys.executable,'-c',{leaf!r}]); pathlib.Path('child.ready').touch(); time.sleep(4); pathlib.Path('child-survived').touch()"
        parent = f"import subprocess,sys,time; subprocess.Popen([sys.executable,'-c',{child!r}]); time.sleep(10)"
        self.plan["checks"] = [
            self.check("server", parent, timeout_seconds=2),
            self.check("next", "import pathlib; pathlib.Path('next-ran').touch()"),
        ]
        code, receipt = self.run_plan()
        self.assertEqual(code, 2)
        self.assertEqual(receipt["checks"][0]["reason"], "timeout")
        self.assertIn(
            receipt["checks"][0]["cleanup"], ("posix_process_group", "windows_job")
        )
        self.assertTrue((self.root / "child.ready").exists())
        self.assertTrue((self.root / "grandchild.ready").exists())
        self.assertTrue((self.root / "next-ran").exists())
        time.sleep(4)
        self.assertFalse((self.root / "survived").exists())
        self.assertFalse((self.root / "child-survived").exists())

    def test_documented_unittest_patterns_ignore_test_names_but_reject_skips(
        self,
    ) -> None:
        example = json.loads(
            (RUNNER.parent / "RUNNER.md")
            .read_text(encoding="utf-8")
            .split("```json", 1)[1]
            .split("```", 1)[0]
        )
        test = self.configure_unittest(
            "import unittest\nclass Example(unittest.TestCase):\n def test_skipped_only_suite(self): self.assertTrue(True)\n"
        )
        for field in ("must_match", "must_not_match"):
            self.plan["checks"][0][field] = example["checks"][0][field]
        code, receipt = self.run_plan()
        self.assertEqual(code, 0)
        self.assertEqual(
            [pattern["status"] for pattern in receipt["checks"][0]["output_patterns"]],
            ["pass", "pass"],
        )
        test.write_text(
            "import unittest\nclass Example(unittest.TestCase):\n @unittest.skip('broken')\n def test_skipped_only_suite(self): self.assertTrue(True)\n"
        )
        self.assertEqual(self.run_plan()[0], 1)

    def wait_for_file(self, path: Path, timeout: float = 5) -> None:
        deadline = time.monotonic() + timeout
        while not path.exists() and time.monotonic() < deadline:
            time.sleep(0.05)
        self.assertTrue(path.exists(), f"child did not reach readiness: {path}")

    def background_command(self, exit_code: int | None = None) -> str:
        child = "import pathlib,time; pathlib.Path('child.ready').touch(); time.sleep(3); pathlib.Path('child-survived').touch()"
        parent = f"import subprocess,sys,time,pathlib; subprocess.Popen([sys.executable,'-c',{child!r}]); deadline=time.monotonic()+5"
        parent += "\nwhile not pathlib.Path('child.ready').exists() and time.monotonic()<deadline: time.sleep(.02)\n"
        parent += "assert pathlib.Path('child.ready').exists()\n"
        parent += (
            "time.sleep(10)" if exit_code is None else f"raise SystemExit({exit_code})"
        )
        return parent

    def test_normal_success_and_failure_cleanup_background_processes(self) -> None:
        for expected in (0, 7):
            with self.subTest(exit_code=expected):
                for name in ("child.ready", "child-survived"):
                    (self.root / name).unlink(missing_ok=True)
                self.plan["checks"] = [
                    self.check("background", self.background_command(expected))
                ]
                code, receipt = self.run_plan()
                self.assertEqual(code, 0 if expected == 0 else 1)
                self.assertEqual(receipt["checks"][0]["exit_code"], expected)
                self.assertIn(
                    receipt["checks"][0]["cleanup"],
                    ("posix_process_group", "windows_job"),
                )
                self.assertTrue((self.root / "child.ready").exists())
                time.sleep(3.2)
                self.assertFalse((self.root / "child-survived").exists())

    def test_interrupt_cleans_background_process_and_skips_later_check(self) -> None:
        signals: list[signal.Signals | None] = (
            [None] if sys.platform == "win32" else [signal.SIGINT, signal.SIGTERM]
        )
        for signum in signals:
            with self.subTest(signal=signum):
                for name in ("child.ready", "child-survived", "later-ran"):
                    (self.root / name).unlink(missing_ok=True)
                self.plan["checks"] = [
                    self.check("background", self.background_command()),
                    self.check(
                        "later", "import pathlib; pathlib.Path('later-ran').touch()"
                    ),
                ]
                self.plan_path.write_text(json.dumps(self.plan), encoding="utf-8")
                command = [
                    sys.executable,
                    str(RUNNER),
                    "--root",
                    str(self.root),
                    "--plan",
                    str(self.plan_path),
                ]
                creationflags = 0
                if sys.platform == "win32":
                    creationflags = subprocess.CREATE_NEW_PROCESS_GROUP
                runner = subprocess.Popen(
                    command,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    creationflags=creationflags,
                    start_new_session=sys.platform != "win32",
                )
                try:
                    self.wait_for_file(self.root / "child.ready")
                    if signum is None:
                        runner.terminate()
                        runner.communicate(timeout=10)
                        self.assertNotEqual(runner.returncode, 0)
                    else:
                        runner.send_signal(signum)
                        stdout, stderr = runner.communicate(timeout=10)
                        self.assertEqual(stderr, "")
                        self.assertEqual(runner.returncode, 128 + signum)
                        receipt = json.loads(stdout)
                        self.assertEqual(receipt["status"], "unknown")
                        self.assertEqual(
                            receipt["checks"][0]["cleanup"], "posix_process_group"
                        )
                        self.assertEqual(receipt["checks"][1]["reason"], "interrupted")
                    time.sleep(3.2)
                    self.assertFalse((self.root / "child-survived").exists())
                    self.assertFalse((self.root / "later-ran").exists())
                finally:
                    if runner.poll() is None:
                        runner.kill()
                        runner.communicate(timeout=10)

    def test_output_is_hashed_and_tails_are_opt_in_and_bounded(self) -> None:
        self.plan["checks"] = [
            self.check(
                "output",
                "import sys; sys.stdout.buffer.write(b'x' * 6000 + bytes([10]))",
            )
        ]
        _, receipt = self.run_plan()
        output = receipt["checks"][0]["stdout"]
        self.assertEqual(
            output["sha256"], hashlib.sha256(b"x" * 6000 + b"\n").hexdigest()
        )
        self.assertEqual(output["bytes"], 6001)
        self.assertNotIn("tail", output)
        _, receipt = self.run_plan(include_output=True)
        output = receipt["checks"][0]["stdout"]
        self.assertTrue(output["truncated"])
        self.assertEqual(len(output["tail"]), 4000)


if __name__ == "__main__":
    unittest.main()
