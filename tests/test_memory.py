import hashlib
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
        (self.root / name / ".git").mkdir()
        return skill / "memory.py"

    def invoke(
        self, *args: str, script: Path | None = None, cwd: Path | None = None
    ) -> subprocess.CompletedProcess[str]:
        runner = script or self.first
        return subprocess.run(
            [sys.executable, str(runner), *args],
            cwd=cwd or runner.parents[3],
            env=self.env,
            text=True,
            encoding="utf-8",
            capture_output=True,
            timeout=10,
        )

    def call(
        self, *args: str, script: Path | None = None, cwd: Path | None = None
    ) -> dict[str, Any]:
        process = self.invoke(*args, script=script, cwd=cwd)
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertEqual(process.stderr, "")
        result: dict[str, Any] = json.loads(process.stdout)
        return result

    def remember(
        self,
        lesson: str = "Check documented retry behavior before changing the response.",
        scope: str = "project",
        tags: tuple[str, ...] = ("retry-policy",),
        evidence: str = "Fixture retry check failed before correction and passed afterward.",
        script: Path | None = None,
        cwd: Path | None = None,
    ) -> dict[str, Any]:
        return self.call(
            "record",
            "--scope",
            scope,
            *(["--approve-personal"] if scope == "personal" else []),
            *[argument for tag in tags for argument in ("--tag", tag)],
            "--lesson",
            lesson,
            "--evidence",
            evidence,
            script=script,
            cwd=cwd,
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

    def test_project_and_curated_precede_personal_on_equal_overlap(self) -> None:
        tags = ("idempotency",)
        self.remember("Check project-specific key reuse.", tags=tags)
        self.remember("Check general key reuse.", scope="personal", tags=tags)
        results = self.call("search", "idempotency")["lessons"]
        self.assertEqual(
            [result["scope"] for result in results],
            ["project", "curated", "personal"],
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
        personal = self.remember(scope="personal")
        self.assertEqual(self.call("forget", first["id"])["status"], "removed")
        matches = self.call("search", "retry-policy")["lessons"]
        self.assertEqual([item["scope"] for item in matches], ["personal"])
        self.assertEqual(self.call("forget", first["id"])["status"], "not_found")
        self.assertEqual(
            self.call("forget", personal["id"], "--scope", "personal")["status"],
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

    def test_spaced_hyphenated_and_multiline_queries_match_equally(self) -> None:
        original = self.call("search", "request-key")["lessons"]
        self.assertEqual(len(original), 1)
        for query in ("request key", "REQUEST KEY", "request\tkey", "request\nkey"):
            with self.subTest(query=query):
                self.assertEqual(self.call("search", query)["lessons"], original)
        for query in ("request", "key", "request unrelated key"):
            with self.subTest(query=query):
                self.assertEqual(self.call("search", query)["lessons"], [])

    def test_multiword_tags_match_only_contiguous_phrases(self) -> None:
        note = self.remember(tags=("rate-limit-policy",))
        matches = self.call("search", "rate limit policy")["lessons"]
        self.assertEqual([item["id"] for item in matches], [note["id"]])
        self.assertEqual(
            self.call("search", "rate limit unrelated policy")["lessons"], []
        )

    def test_global_install_uses_working_checkout_and_nested_directory(self) -> None:
        global_script = self.install("global")
        first = self.first.parents[3]
        second = self.second.parents[3]
        nested = first / "src" / "api"
        nested.mkdir(parents=True)
        saved = self.remember(script=global_script, cwd=nested)
        result = self.call("search", "retry-policy", script=global_script, cwd=first)
        self.assertEqual([item["id"] for item in result["lessons"]], [saved["id"]])
        other = self.call("search", "retry-policy", script=global_script, cwd=second)
        self.assertEqual(other["lessons"], [])
        self.assertEqual(result["project_id"], saved["source_project"])
        self.assertNotEqual(other["project_id"], result["project_id"])

    def test_global_install_without_git_uses_current_folder(self) -> None:
        global_script = self.install("global")
        first = self.root / "plain-first"
        second = self.root / "plain-second"
        first.mkdir()
        second.mkdir()
        saved = self.remember(script=global_script, cwd=first)
        match = self.call("search", "retry-policy", script=global_script, cwd=first)
        self.assertEqual([note["id"] for note in match["lessons"]], [saved["id"]])
        other = self.call("search", "retry-policy", script=global_script, cwd=second)
        self.assertEqual(other["lessons"], [])

    def test_copied_project_record_cannot_claim_another_project(self) -> None:
        original = self.remember()
        path = next(self.home.rglob(f"{original['id']}.json"))
        second_id = self.call("search", "retry-policy", script=self.second)[
            "project_id"
        ]
        destination = self.home / "projects" / second_id / path.name
        destination.parent.mkdir(parents=True)
        shutil.copyfile(path, destination)
        result = self.call("search", "retry-policy", script=self.second)
        self.assertEqual(result["lessons"], [])
        self.assertEqual(result["skipped_records"], 1)

    def test_git_worktree_marker_file_resolves_nested_directory(self) -> None:
        first = self.first.parents[3]
        (first / ".git").rmdir()
        (first / ".git").write_text("gitdir: ../worktree", encoding="utf-8")
        nested = first / "nested"
        nested.mkdir()
        saved = self.remember(cwd=nested)
        result = self.call("search", "retry policy", cwd=first)
        self.assertEqual([item["id"] for item in result["lessons"]], [saved["id"]])

    def test_personal_record_requires_explicit_approval_and_stores_provenance(
        self,
    ) -> None:
        process = self.invoke(
            "record",
            "--scope",
            "personal",
            "--tag",
            "retry-policy",
            "--lesson",
            "Inspect documented retry behavior.",
            "--evidence",
            "Observed regression and correction.",
        )
        self.assertEqual(process.returncode, 1)
        self.assertIn("--approve-personal", process.stderr)
        self.assertFalse(self.home.exists())
        approved = self.remember(scope="personal")
        result = self.call("search", "retry policy", script=self.second)
        item = result["lessons"][0]
        self.assertTrue(item["personal_approved"])
        self.assertEqual(item["source_project"], approved["source_project"])
        self.assertNotEqual(item["source_project"], result["project_id"])
        path = next(self.home.rglob(f"{approved['id']}.json"))
        self.assertEqual(
            json.loads(path.read_text(encoding="utf-8"))["source_project"],
            approved["source_project"],
        )

    def test_unapproved_legacy_personal_notes_are_not_retrieved(self) -> None:
        saved = self.remember()
        local = next(self.home.rglob(f"{saved['id']}.json"))
        entry = json.loads(local.read_text(encoding="utf-8"))
        personal = self.home / "personal" / local.name
        personal.parent.mkdir()
        entry.pop("source_project")
        entry.pop("personal_approved")
        personal.write_text(json.dumps(entry), encoding="utf-8")
        result = self.call("search", "retry policy", script=self.second)
        self.assertEqual(result["lessons"], [])
        self.assertEqual(result["skipped_records"], 1)
        self.assertTrue(personal.exists())
        local.write_text(json.dumps(entry), encoding="utf-8")
        current = self.call("search", "retry policy")
        self.assertEqual(
            current["lessons"][0]["source_project"], saved["source_project"]
        )
        self.assertEqual(current["lessons"][0]["id"], saved["id"])

    def test_tampered_personal_provenance_is_rejected(self) -> None:
        note = self.remember(scope="personal")
        path = next(self.home.rglob(f"{note['id']}.json"))
        entry = json.loads(path.read_text(encoding="utf-8"))
        entry["source_project"] = "0" * 64
        path.write_text(json.dumps(entry), encoding="utf-8")
        result = self.call("search", "retry-policy", script=self.second)
        self.assertEqual(result["lessons"], [])
        self.assertEqual(result["skipped_records"], 1)

    def test_personal_notes_from_different_sources_have_distinct_ids(self) -> None:
        first = self.remember(scope="personal")
        second = self.remember(scope="personal", script=self.second)
        self.assertNotEqual(first["id"], second["id"])
        matches = self.call("search", "retry policy")["lessons"]
        self.assertEqual(
            {entry["id"] for entry in matches}, {first["id"], second["id"]}
        )

    def test_corrupt_curated_entry_does_not_hide_other_notes(self) -> None:
        self.remember(tags=("idempotency",))
        path = self.first.with_name("lessons.json")
        entries = json.loads(path.read_text(encoding="utf-8"))
        entries.insert(0, {"invalid": True})
        path.write_text(json.dumps(entries), encoding="utf-8")
        result = self.call("search", "idempotency")
        self.assertEqual(result["skipped_records"], 1)
        self.assertEqual(
            [item["scope"] for item in result["lessons"]], ["project", "curated"]
        )

    def test_corrupt_or_missing_curated_file_preserves_private_notes(self) -> None:
        saved = self.remember()
        path = self.first.with_name("lessons.json")
        for content in ("not JSON", "{}"):
            with self.subTest(content=content):
                path.write_text(content, encoding="utf-8")
                result = self.call("search", "retry-policy")
                self.assertEqual(result["skipped_records"], 1)
                self.assertEqual(
                    [item["id"] for item in result["lessons"]], [saved["id"]]
                )
        path.unlink()
        self.assertEqual(self.call("search", "retry-policy")["skipped_records"], 1)

    def test_errors_survive_windows_legacy_code_page(self) -> None:
        self.env["PYTHONIOENCODING"] = "cp1252"
        self.env["PYTHONUTF8"] = "0"
        invalid = self.invoke(
            "record", "--tag", "retry", "--lesson", "", "--evidence", "proof"
        )
        self.assertEqual(invalid.returncode, 1)
        self.assertIn("1-360 characters", invalid.stderr)
        argparse_error = self.invoke("search", "retry", "--unknown-café")
        self.assertNotEqual(argparse_error.returncode, 0)
        self.assertIn("café", argparse_error.stderr)

    def test_same_text_different_evidence_and_tags_keeps_distinct_notes(self) -> None:
        first = self.remember()
        second = self.remember(
            evidence="Another independently observed correction.",
            tags=("retry-policy", "replay"),
        )
        results = self.call("search", "retry policy replay")["lessons"]
        self.assertEqual([item["id"] for item in results], [second["id"], first["id"]])
        self.assertEqual(results[0]["lesson"], results[1]["lesson"])

    def test_re_record_repairs_corrupt_matching_file(self) -> None:
        saved = self.remember()
        path = next(self.home.rglob(f"{saved['id']}.json"))
        path.write_text("corrupt", encoding="utf-8")
        replacement = self.remember()
        self.assertEqual(replacement["id"], saved["id"])
        result = self.call("search", "retry-policy")
        self.assertEqual(result["skipped_records"], 0)
        self.assertEqual([item["id"] for item in result["lessons"]], [saved["id"]])

    def test_forget_missing_record_is_idempotent(self) -> None:
        nonexistent = hashlib.sha256(b"not recorded").hexdigest()
        self.assertEqual(self.call("forget", nonexistent)["status"], "not_found")
        self.assertFalse(self.home.exists())

    def test_curated_notes_cannot_be_removed_by_local_forget(self) -> None:
        note = self.call("search", "idempotency")["lessons"][0]
        self.assertEqual(self.call("forget", note["id"])["status"], "not_found")
        self.assertEqual(self.call("search", "idempotency")["lessons"], [note])


if __name__ == "__main__":
    unittest.main()
