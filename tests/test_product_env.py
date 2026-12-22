import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".claude/skills/kiss/product_env.py"


class ProductEnvironmentTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.project = Path(temporary.name)
        self.environment = dict(os.environ, PATH="")

    def invoke(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--project", str(self.project), *arguments],
            env=self.environment,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=10,
        )

    def report(self, *arguments: str) -> dict[str, Any]:
        result = self.invoke(*arguments)
        self.assertEqual(result.returncode, 0, result.stderr)
        report: dict[str, Any] = json.loads(result.stdout)
        return report

    def test_candidates_are_not_requirements(self) -> None:
        report = self.report("--target", "game")
        self.assertIn("godot", report["path_inventory"])
        self.assertIn("RobloxStudio", report["path_inventory"])
        self.assertEqual(report["required_on_path"], [])
        self.assertEqual(report["required_not_on_path"], [])

    def test_selected_missing_tool_is_reported_once(self) -> None:
        report = self.report(
            "--target",
            "desktop",
            "--require",
            "kiss-missing-tool",
            "--require",
            "kiss-missing-tool",
        )
        self.assertEqual(report["required_on_path"], ["kiss-missing-tool"])
        self.assertEqual(report["required_not_on_path"], ["kiss-missing-tool"])

    def test_path_hit_is_not_executed_or_treated_as_verified(self) -> None:
        suffix = ".exe" if os.name == "nt" else ""
        tool = self.project / f"test-engine{suffix}"
        tool.write_bytes(b"not an executable program")
        tool.chmod(0o755)
        self.environment["PATH"] = str(self.project)
        self.environment["PATHEXT"] = ".EXE"
        report = self.report("--target", "game", "--require", tool.name)
        self.assertEqual(Path(report["path_inventory"][tool.name]), tool)
        self.assertEqual(report["required_not_on_path"], [])
        for key in ("runtime_status", "connector_status", "release_artifact_status"):
            self.assertEqual(report[key], "unverified")

    def test_project_markers_are_read_only_and_contents_are_not_exposed(self) -> None:
        marker = self.project / ".mcp.json"
        secret = "private example credential"
        marker.write_text(secret, encoding="utf-8")
        report = self.report("--target", "other")
        self.assertIn(".mcp.json", report["project_markers"])
        self.assertNotIn(secret, json.dumps(report))
        self.assertEqual(list(self.project.iterdir()), [marker])
        self.assertEqual(marker.read_text(encoding="utf-8"), secret)

    def test_commands_and_paths_are_rejected(self) -> None:
        for name in ("../engine", "tool --install", "tool;other", "/bin/tool"):
            with self.subTest(name=name):
                result = self.invoke("--target", "other", "--require", name)
                self.assertEqual(result.returncode, 2)
                self.assertIn("executable names", result.stderr)

    def test_invalid_target_and_non_directory_are_rejected(self) -> None:
        self.assertEqual(self.invoke("--target", "unknown").returncode, 2)
        file = self.project / "not-a-directory"
        file.touch()
        self.project = file
        self.assertEqual(self.invoke("--target", "other").returncode, 2)

    def test_whole_product_guidance_is_linked_from_entry_points(self) -> None:
        self.assertIn("PRODUCT.md", (ROOT / "CLAUDE.md").read_text(encoding="utf-8"))
        self.assertIn(
            "PRODUCT.md", (SCRIPT.parent / "SKILL.md").read_text(encoding="utf-8")
        )
        self.assertTrue((SCRIPT.parent / "PRODUCT.md").is_file())
