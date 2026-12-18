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
