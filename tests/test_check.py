import shutil
import tempfile
import unittest
from pathlib import Path

from scripts.check import REVIEWER_SAFETY, source_violations, validate, validate_source


class ValidationTests(unittest.TestCase):
    def test_repository(self) -> None:
        errors, agents, skills = validate(Path(__file__).resolve().parents[1])
        self.assertEqual(errors, [])
        self.assertGreater(agents, 0)
        self.assertGreater(skills, 0)

    def test_empty_repository_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            errors, _, _ = validate(Path(directory))
            self.assertTrue(errors)

    def test_reviewer_write_tool_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            folder = root / ".claude/agents"
            folder.mkdir(parents=True)
            (folder / "reviewer.md").write_text(
                "---\nname: reviewer\ndescription: review\ntools: Read, Grep, Glob, Write\n---\n"
            )
            errors, _, _ = validate(root)
            self.assertTrue(any("unexpected write tools" in e for e in errors))

    def fixture(self) -> Path:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        shutil.copytree(
            Path(__file__).resolve().parents[1] / ".claude", root / ".claude"
        )
        return root

    def test_missing_skill_file_is_detected(self) -> None:
        root = self.fixture()
        (root / ".claude/skills/test-the-test/SKILL.md").unlink()
        errors, _, _ = validate(root)
        self.assertTrue(any("missing skill file" in error for error in errors))

    def test_bad_reference_is_detected_even_alongside_good_reference(self) -> None:
        root = self.fixture()
        path = root / ".claude/skills/kiss/SKILL.md"
        with path.open("a", encoding="utf-8") as file:
            file.write("\nUse `nonexistent-reviewer`.\n")
        errors, _, _ = validate(root)
        self.assertTrue(
            any(
                "unknown agent or skill reference nonexistent-reviewer" in error
                for error in errors
            )
        )

    def test_duplicate_frontmatter_field_is_not_silently_accepted(self) -> None:
        root = self.fixture()
        path = root / ".claude/agents/quality-judge.md"
        path.write_text(
            path.read_text().replace(
                "name: quality-judge", "name: fake\nname: quality-judge", 1
            )
        )
        errors, _, _ = validate(root)
        self.assertTrue(
            any("duplicate frontmatter field name" in error for error in errors)
        )

    def test_bash_reviewer_must_have_inline_safety_rule(self) -> None:
        root = self.fixture()
        path = root / ".claude/agents/quality-judge.md"
        path.write_text(path.read_text().replace(REVIEWER_SAFETY, ""))
        errors, _, _ = validate(root)
        self.assertTrue(
            any("missing inline read-only safety rule" in error for error in errors)
        )

    def test_settings_must_be_an_object(self) -> None:
        root = self.fixture()
        (root / ".claude/settings.json").write_text("[]", encoding="utf-8")
        errors, _, _ = validate(root)
        self.assertTrue(any("must contain a JSON object" in error for error in errors))


class SourceValidationTests(unittest.TestCase):
    def inspect(self, source: str) -> list[str]:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "example.py"
            path.write_text(source, encoding="utf-8")
            return source_violations(path)

    def test_repository_has_no_prose_comments_or_docstrings(self) -> None:
        self.assertEqual(validate_source(Path(__file__).resolve().parents[1]), [])

    def test_comment_is_rejected_even_when_code_is_valid(self) -> None:
        errors = self.inspect("value = 1  # explanation instead of behavior\n")
        self.assertEqual(len(errors), 1)
        self.assertIn(":1: code comment", errors[0])

    def test_hash_inside_string_is_not_a_comment(self) -> None:
        self.assertEqual(self.inspect('value = "# not a comment"\n'), [])

    def test_narrative_docstrings_cannot_bypass_comment_policy(self) -> None:
        errors = self.inspect(
            '"""module prose"""\ndef run():\n    """function prose"""\n    return 1\n'
        )
        self.assertEqual(len(errors), 2)
        self.assertTrue(all("narrative docstring" in error for error in errors))

    def test_invalid_python_is_not_silently_accepted(self) -> None:
        for source in ("def broken(\n", "return 1\n"):
            with self.subTest(source=source):
                errors = self.inspect(source)
                self.assertTrue(
                    any("could not check Python source" in error for error in errors)
                )
