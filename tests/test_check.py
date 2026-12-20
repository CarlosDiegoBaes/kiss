import tempfile
import unittest
from pathlib import Path
from scripts.check import validate

class ValidationTests(unittest.TestCase):
    def test_repository(self):
        errors, agents, skills = validate(Path(__file__).resolve().parents[1])
        self.assertEqual(errors, [])
        self.assertGreater(agents, 0)
        self.assertGreater(skills, 0)

    def test_empty_repository_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            errors, _, _ = validate(Path(directory))
            self.assertTrue(errors)

    def test_reviewer_write_tool_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            folder = root / ".claude/agents"
            folder.mkdir(parents=True)
            (folder / "reviewer.md").write_text("---\nname: reviewer\ndescription: review\ntools: Read, Grep, Glob, Write\n---\n")
            errors, _, _ = validate(root)
            self.assertTrue(any("unexpected write tools" in e for e in errors))

    def fixture(self):
        import shutil
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        shutil.copytree(Path(__file__).resolve().parents[1] / ".claude", root / ".claude")
        return root

    def test_missing_skill_file_is_detected(self):
        root = self.fixture()
        (root / ".claude/skills/test-the-test/SKILL.md").unlink()
        errors, _, _ = validate(root)
        self.assertTrue(any("missing skill file" in error for error in errors))

    def test_bad_reference_is_detected_even_alongside_good_reference(self):
        root = self.fixture()
        path = root / ".claude/skills/kiss/SKILL.md"
        with path.open("a", encoding="utf-8") as file:
            file.write("\nUse `nonexistent-reviewer`.\n")
        errors, _, _ = validate(root)
        self.assertTrue(any("unknown agent or skill reference nonexistent-reviewer" in error for error in errors))

    def test_duplicate_frontmatter_field_is_not_silently_accepted(self):
        root = self.fixture()
        path = root / ".claude/agents/quality-judge.md"
        path.write_text(path.read_text().replace("name: quality-judge", "name: fake\nname: quality-judge", 1))
        errors, _, _ = validate(root)
        self.assertTrue(any("duplicate frontmatter field name" in error for error in errors))

    def test_settings_must_be_an_object(self):
        root = self.fixture()
        (root / ".claude/settings.json").write_text("[]", encoding="utf-8")
        errors, _, _ = validate(root)
        self.assertTrue(any("must contain a JSON object" in error for error in errors))
