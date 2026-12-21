import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

SOURCE = Path(__file__).resolve().parents[1] / ".claude/skills/learn-from-failure"


class MemoryTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.home = self.root / "private-notebook"
        self.first = self.install("first")
        self.second = self.install("second")
        self.env = dict(os.environ)
        self.env.pop("KISS_MEMORY", None)
        self.env["KISS_MEMORY_HOME"] = str(self.home)

    def install(self, name: str) -> Path:
        skill = self.root / name / ".claude/skills/learn-from-failure"
        shutil.copytree(SOURCE, skill)
        return skill / "memory.py"

    def invoke(
        self, *args: str, script: Path | None = None
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(script or self.first), *args],
            env=self.env,
            text=True,
            encoding="utf-8",
            capture_output=True,
            timeout=10,
        )

    def call(self, *args: str, script: Path | None = None) -> dict[str, Any]:
        process = self.invoke(*args, script=script)
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertEqual(process.stderr, "")
        result: dict[str, Any] = json.loads(process.stdout)
        return result

    def remember(
        self,
        lesson: str = "Check documented retry behavior before changing the response.",
        scope: str = "project",
        tags: tuple[str, ...] = ("retry-policy",),
    ) -> dict[str, Any]:
        return self.call(
            "record",
            "--scope",
            scope,
            *[argument for tag in tags for argument in ("--tag", tag)],
            "--lesson",
            lesson,
            "--evidence",
            "Fixture retry check failed before correction and passed afterward.",
        )

    def test_curated_notes_match_specific_tags_without_writing(self) -> None:
        result = self.call("search", "idempotency request-key")
        self.assertEqual(result["status"], "ok")
        self.assertEqual(len(result["lessons"]), 1)
        self.assertEqual(result["lessons"][0]["scope"], "curated")
        self.assertIn("do not assume", result["lessons"][0]["lesson"])
        self.assertFalse(self.home.exists())

    def test_irrelevant_and_empty_queries_do_not_retrieve(self) -> None:
        for query in ("button padding", ""):
            with self.subTest(query=query):
                self.assertEqual(self.call("search", query)["lessons"], [])

    def test_verified_note_persists_between_processes_and_deduplicates(self) -> None:
        first = self.remember()
        second = self.remember()
        results = self.call("search", "retry-policy")["lessons"]
        self.assertEqual(first["id"], second["id"])
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["id"], first["id"])
        self.assertEqual(results[0]["scope"], "project")
        self.assertEqual(len(list(self.home.rglob("*.json"))), 1)
        self.assertFalse(list((self.root / "first").rglob(f"{first['id']}.json")))

    def test_project_scope_does_not_cross_repositories(self) -> None:
        self.remember()
        result = self.call("search", "retry-policy", script=self.second)
        self.assertEqual(result["lessons"], [])

    def test_personal_note_follows_user_across_projects(self) -> None:
        self.remember(scope="personal")
        result = self.call("search", "retry-policy", script=self.second)
        self.assertEqual(len(result["lessons"]), 1)
        self.assertEqual(result["lessons"][0]["scope"], "personal")

    def test_search_ranks_specific_matches_and_limits_results(self) -> None:
        for index in range(5):
            self.remember(lesson=f"Inspect retry case {index}.")
        winner = self.remember(
            lesson="Inspect both retry and replay behavior.",
            tags=("retry-policy", "replay"),
        )
        results = self.call("search", "retry-policy replay")["lessons"]
        self.assertEqual(len(results), 3)
        self.assertEqual(results[0]["id"], winner["id"])

    def test_project_precedes_personal_and_curated_on_equal_overlap(self) -> None:
        tags = ("idempotency",)
        self.remember("Check project-specific key reuse.", tags=tags)
        self.remember("Check general key reuse.", scope="personal", tags=tags)
        results = self.call("search", "idempotency")["lessons"]
        self.assertEqual(
            [result["scope"] for result in results],
            ["project", "personal", "curated"],
        )

    def test_corrupt_record_does_not_hide_valid_record(self) -> None:
        first = self.remember()
        self.remember("Verify retry behavior after a restart.")
        path = next(self.home.rglob(f"{first['id']}.json"))
        path.write_text("invalid JSON", encoding="utf-8")
        result = self.call("search", "retry-policy")
        self.assertEqual(result["skipped_records"], 1)
        self.assertEqual(len(result["lessons"]), 1)

    def test_tampered_valid_json_and_oversized_record_are_skipped(self) -> None:
        first = self.remember()
        path = next(self.home.rglob(f"{first['id']}.json"))
        entry = json.loads(path.read_text(encoding="utf-8"))
        entry["lesson"] = "Changed note"
        path.write_text(json.dumps(entry), encoding="utf-8")
        other = path.with_name("a" * 64 + ".json")
        other.write_text("x" * 5000, encoding="utf-8")
        result = self.call("search", "retry-policy")
        self.assertEqual(result["skipped_records"], 2)
        self.assertEqual(result["lessons"], [])

    def test_disabled_mode_prevents_retrieval_and_mutations(self) -> None:
        saved = self.remember()
        before = list(self.home.rglob("*.json"))
        self.env["KISS_MEMORY"] = "off"
        self.assertEqual(self.remember()["status"], "disabled")
        self.assertEqual(self.call("search", "retry-policy")["status"], "disabled")
        self.assertEqual(self.call("forget", saved["id"])["status"], "disabled")
        self.assertEqual(before, list(self.home.rglob("*.json")))
        self.env.pop("KISS_MEMORY")
        self.assertEqual(len(self.call("search", "retry-policy")["lessons"]), 1)

    def test_disabled_mode_does_not_create_storage(self) -> None:
        self.env["KISS_MEMORY"] = "off"
        self.remember()
        self.assertFalse(self.home.exists())

    def test_forget_removes_only_selected_scope(self) -> None:
        first = self.remember()
        self.remember(scope="personal")
        self.assertEqual(self.call("forget", first["id"])["status"], "removed")
        matches = self.call("search", "retry-policy")["lessons"]
        self.assertEqual([item["scope"] for item in matches], ["personal"])
        self.assertEqual(self.call("forget", first["id"])["status"], "not_found")
        self.assertEqual(
            self.call("forget", first["id"], "--scope", "personal")["status"],
            "removed",
        )
        self.assertEqual(self.call("search", "retry-policy")["lessons"], [])

    def test_invalid_record_and_traversal_are_rejected(self) -> None:
        for args in (
            ("record", "--tag", "retry!", "--lesson", "note", "--evidence", "proof"),
            ("record", "--tag", "retry", "--lesson", "note", "--evidence", ""),
            ("record", "--tag", "retry", "--lesson", "x" * 361, "--evidence", "proof"),
            ("forget", "../other"),
        ):
            with self.subTest(args=args):
                self.assertNotEqual(self.invoke(*args).returncode, 0)
        self.assertFalse(self.home.exists())

    def test_unicode_record_round_trips(self) -> None:
        lesson = "🐋" * 360
        self.call(
            "record",
            "--tag",
            "whale",
            "--lesson",
            lesson,
            "--evidence",
            "🐋" * 360,
        )
        result = self.call("search", "whale")
        self.assertEqual(result["lessons"][0]["lesson"], lesson)

    def test_curated_notes_cannot_be_removed_by_local_forget(self) -> None:
        note = self.call("search", "idempotency")["lessons"][0]
        self.assertEqual(self.call("forget", note["id"])["status"], "not_found")
        self.assertEqual(self.call("search", "idempotency")["lessons"], [note])


if __name__ == "__main__":
    unittest.main()
