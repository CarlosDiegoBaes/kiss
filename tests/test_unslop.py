import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

from scripts.check import fields

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".claude/skills/unslop"
HELPER = SKILL / "blueprint.py"
EXAMPLE = ROOT / "experiments/unslop/example"
DOCUMENTS = (
    "SCOPE.md",
    "REQUIREMENTS.md",
    "ARCHITECTURE.md",
    "DIAGRAMS.md",
    "DECISIONS.md",
    "ACCEPTANCE.md",
)
MODES = ("plan", "think", "build", "eval", "fix", "simplify", "learn")


class UnslopConfigurationTests(unittest.TestCase):
    def test_single_explicit_skill_dispatches_to_seven_guides(self) -> None:
        path = SKILL / "SKILL.md"
        metadata = fields(path)
        self.assertEqual(metadata["name"], "unslop")
        self.assertEqual(metadata["disable-model-invocation"], "true")
        self.assertIn("$ARGUMENTS", path.read_text(encoding="utf-8"))
        routes = re.findall(
            r"^\| ([a-z]+) \| \[([A-Z]+\.md)\]\(([A-Z]+\.md)\) \|",
            path.read_text(encoding="utf-8"),
            re.MULTILINE,
        )
        self.assertEqual([mode for mode, _, _ in routes], list(MODES))
        for mode, label, target in routes:
            with self.subTest(mode=mode):
                self.assertEqual(target, mode.upper() + ".md")
                self.assertEqual(label, target)
                self.assertTrue((SKILL / target).is_file())
        self.assertTrue((SKILL / "BLUEPRINT.md").is_file())

    def test_guides_reference_existing_files(self) -> None:
        for guide in SKILL.glob("*.md"):
            for target in re.findall(
                r"\]\(([^)\s]+\.md)(?:#[^)]+)?\)",
                guide.read_text(encoding="utf-8"),
            ):
                with self.subTest(guide=guide.name, target=target):
                    self.assertTrue((guide.parent / target).is_file())

    def test_default_entrypoints_share_one_controller(self) -> None:
        controller = ROOT / ".claude/skills/kiss/SKILL.md"
        for path in (ROOT / "CLAUDE.md", SKILL / "SKILL.md"):
            with self.subTest(path=path.relative_to(ROOT)):
                targets = re.findall(
                    r"\]\(([^)\s]+\.md)(?:#[^)]+)?\)",
                    path.read_text(encoding="utf-8"),
                )
                self.assertIn(
                    controller, {(path.parent / target).resolve() for target in targets}
                )

    def test_controller_connects_existing_capabilities(self) -> None:
        controller = ROOT / ".claude/skills/kiss/SKILL.md"
        text = controller.read_text(encoding="utf-8")
        targets = re.findall(r"\]\(([^)\s]+\.md)(?:#[^)]+)?\)", text)
        local_targets = {(controller.parent / target).resolve() for target in targets}
        for path in local_targets:
            self.assertTrue(path.is_file(), str(path))
        capabilities = {
            path / "SKILL.md"
            for path in (ROOT / ".claude/skills").iterdir()
            if path.is_dir() and path.name not in {"kiss", "unslop"}
        }
        self.assertTrue(capabilities <= local_targets)
        self.assertIn(ROOT / "orchestration/README.md", local_targets)
        self.assertIn(SKILL / "BLUEPRINT.md", local_targets)

    def test_production_guidance_is_reused_by_existing_workflows(self) -> None:
        guide = ROOT / ".claude/skills/verify-everything/PRODUCTION.md"
        self.assertTrue(guide.is_file())
        routes = (
            ROOT / "orchestration/README.md",
            guide.parent / "SKILL.md",
            SKILL / "PLAN.md",
            SKILL / "THINK.md",
            SKILL / "BUILD.md",
            SKILL / "EVAL.md",
        )
        for path in routes:
            with self.subTest(path=path.relative_to(ROOT)):
                targets = re.findall(
                    r"\]\(([^)\s]+\.md)(?:#[^)]+)?\)",
                    path.read_text(encoding="utf-8"),
                )
                self.assertIn(
                    guide, {(path.parent / target).resolve() for target in targets}
                )

    def test_example_is_unapproved_and_contains_eight_drawings(self) -> None:
        folder = EXAMPLE / ".kiss/blueprint"
        self.assertFalse((folder / "APPROVAL.md").exists())
        self.assertEqual({path.name for path in folder.glob("*.md")}, set(DOCUMENTS))
        diagrams = (folder / "DIAGRAMS.md").read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r"^```mermaid$", diagrams, re.M)), 8)


class BlueprintTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / "project with spaces"
        shutil.copytree(EXAMPLE, self.root)
        self.directory = self.root / ".kiss/blueprint"

    def invoke(
        self, *args: str, explicit_root: bool = True
    ) -> subprocess.CompletedProcess[str]:
        root_args = ["--root", str(self.root)] if explicit_root else []
        return subprocess.run(
            [sys.executable, str(HELPER), *args, *root_args],
            cwd=self.root,
            text=True,
            encoding="utf-8",
            capture_output=True,
            timeout=15,
        )

    def call(self, *args: str, expected: int = 0) -> dict[str, Any]:
        process = self.invoke(*args)
        self.assertEqual(process.returncode, expected, process.stderr + process.stdout)
        result: dict[str, Any] = json.loads(process.stdout)
        return result

    def test_snapshot_and_check_are_read_only(self) -> None:
        before = {
            p.relative_to(self.root): p.read_bytes() for p in self.root.rglob("*.md")
        }
        snapshot = self.call("snapshot")
        self.assertRegex(snapshot["blueprint_sha256"], r"^[a-f0-9]{64}$")
        self.assertEqual(set(snapshot["files"]), set(DOCUMENTS))
        self.assertEqual(
            self.call("check", "--expected-sha256", snapshot["blueprint_sha256"])[
                "status"
            ],
            "ok",
        )
        after = {
            p.relative_to(self.root): p.read_bytes() for p in self.root.rglob("*.md")
        }
        self.assertEqual(before, after)
        self.assertFalse((self.directory / "APPROVAL.md").exists())
        files = [p for p in self.root.rglob("*") if p.is_file()]
        self.assertEqual(len(files), len(DOCUMENTS))

    def test_current_directory_not_install_directory_is_default_root(self) -> None:
        process = self.invoke("snapshot", explicit_root=False)
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertEqual(
            json.loads(process.stdout)["blueprint_sha256"],
            self.call("snapshot")["blueprint_sha256"],
        )

    def test_every_approved_document_changes_fingerprint(self) -> None:
        snapshot = self.call("snapshot")
        for name in DOCUMENTS:
            with self.subTest(name=name):
                path = self.directory / name
                original = path.read_bytes()
                path.write_bytes(original + b"\nChanged contract.\n")
                mismatch = self.call(
                    "check",
                    "--expected-sha256",
                    snapshot["blueprint_sha256"],
                    expected=1,
                )
                self.assertEqual(mismatch["status"], "mismatch")
                self.assertNotEqual(mismatch["files"][name], snapshot["files"][name])
                path.write_bytes(original)
        self.assertEqual(self.call("snapshot"), snapshot)

    def test_missing_empty_invalid_utf8_and_oversized_documents_are_rejected(
        self,
    ) -> None:
        path = self.directory / "ARCHITECTURE.md"
        original = path.read_bytes()
        path.unlink()
        self.assertEqual(self.call("snapshot", expected=2)["status"], "invalid")
        for data in (b" \n", b"\xff", b"x" * (2 * 1024 * 1024 + 1)):
            with self.subTest(size=len(data)):
                path.write_bytes(data)
                self.assertEqual(self.call("snapshot", expected=2)["status"], "invalid")
        path.write_bytes(original)
        self.assertEqual(self.call("snapshot")["status"], "ok")

    def test_missing_or_empty_mermaid_block_is_rejected(self) -> None:
        path = self.directory / "DIAGRAMS.md"
        for text in (
            "# No drawings",
            "```mermaid\n\n```\n",
            "```mermaid\nflowchart TD\n",
        ):
            with self.subTest(text=text):
                path.write_text(text, encoding="utf-8")
                self.assertEqual(self.call("snapshot", expected=2)["status"], "invalid")

    def test_proposed_revision_does_not_change_active_fingerprint(self) -> None:
        active = self.call("snapshot")
        self.assertEqual(
            self.call("snapshot", "--proposed", expected=2)["status"], "invalid"
        )
        proposed = self.directory / "proposed"
        proposed.mkdir()
        for name in DOCUMENTS:
            shutil.copyfile(self.directory / name, proposed / name)
        (proposed / "SCOPE.md").write_text("Different scope", encoding="utf-8")
        candidate = self.call("snapshot", "--proposed")
        self.assertTrue(candidate["proposed"])
        self.assertNotEqual(candidate["blueprint_sha256"], active["blueprint_sha256"])
        self.assertEqual(self.call("snapshot"), active)
        self.assertEqual(
            self.call(
                "check",
                "--proposed",
                "--expected-sha256",
                candidate["blueprint_sha256"],
            )["status"],
            "ok",
        )

    def test_crlf_checkout_preserves_fingerprint(self) -> None:
        original = self.call("snapshot")
        for name in DOCUMENTS:
            file = self.directory / name
            data = file.read_text(encoding="utf-8")
            file.write_bytes(data.replace("\n", "\r\n").encode("utf-8"))
        self.assertEqual(self.call("snapshot"), original)

    def test_check_rejects_invalid_or_missing_expected_digest(self) -> None:
        for args in (
            ("check",),
            ("check", "--expected-sha256", "not-a-digest"),
            ("snapshot", "--expected-sha256", "a" * 64),
        ):
            with self.subTest(args=args):
                process = self.invoke(*args)
                self.assertNotEqual(process.returncode, 0)
                self.assertIn("expected-sha256", process.stderr)


if __name__ == "__main__":
    unittest.main()
