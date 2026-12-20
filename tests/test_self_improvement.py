import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "experiments/self-improvement/loop.py"
SPEC = importlib.util.spec_from_file_location("evolution", SCRIPT)
evolution = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(evolution)


class EvolutionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        for folder in (".claude", "orchestration"):
            shutil.copytree(ROOT / folder, self.repo / folder, ignore=shutil.ignore_patterns("__pycache__"))
        for name in ("CLAUDE.md", "BELIEFS.md"):
            shutil.copyfile(ROOT / name, self.repo / name)
        def git(*argv):
            return subprocess.check_output(["git", "-C", str(self.repo), *argv], stderr=subprocess.STDOUT)
        git("init", "-q")
        git("add", "-A")
        git("-c", "user.name=Tester", "-c", "user.email=test@example.invalid", "commit", "-qm", "baseline")
        self.commit = git("rev-parse", "HEAD").decode().strip()
        self.target = ".claude/skills/kiss/SKILL.md"
        self.proposer_input = self.root / "propose.py"
        self.proposer_input.write_text(
            "import json,sys\nfrom pathlib import Path\n"
            "r=json.loads(Path(sys.argv[1]).read_text())\n"
            "Path(sys.argv[2]).write_text(json.dumps({'replacement':r['current_text']+'\\nTest evidence marker.\\n','rationale':'controlled example'}))\n",
            encoding="utf-8",
        )
        self.evaluator = self.root / "evaluate.py"
        self.plan = {"target": self.target, "failure": "Known failure in the controlled adapter.",
                     "proposer": [sys.executable, str(self.proposer_input)],
                     "evaluator": [sys.executable, str(self.evaluator)],
                     "cases": {"fixture": ["accept"]}, "locked_files": [str(self.evaluator), str(self.proposer_input)],
                     "rounds": 1, "repeats": 3, "timeout_seconds": 10}
        self.plan_path = self.root / "plan.json"
        self.out = self.root / "output"

    def execute(self, body):
        self.evaluator.write_text(
            "import json,sys\nfrom pathlib import Path\n"
            "r=json.loads(Path(sys.argv[1]).read_text())\n"
            f"candidate='Test evidence marker.' in (Path(r['config'])/{self.target!r}).read_text(encoding='utf-8')\n"
            + body
            + "p=Path(sys.argv[2]); result=json.loads(p.read_text())\n"
              "p.with_name('trace.txt').write_text('controlled adapter trace')\n"
              "p.with_name('oracle.json').write_text(json.dumps(result['checks']))\n"
              "result['evidence']={'trace':'trace.txt','oracle':'oracle.json'}\n"
              "p.write_text(json.dumps(result))\n", encoding="utf-8")
        self.plan_path.write_text(json.dumps(self.plan), encoding="utf-8")
        run = subprocess.run([sys.executable, str(SCRIPT), "--repo", str(self.repo),
                              "--commit", self.commit, "--plan", str(self.plan_path), "--out", str(self.out)],
                             capture_output=True, text=True, timeout=90)
        return run.returncode, json.loads(run.stdout)

    def test_retain_repeatable_improvement_without_editing_repo(self):
        original = (self.repo / self.target).read_bytes()
        code, report = self.execute(
            "Path(sys.argv[2]).write_text(json.dumps({'checks':{'accept':candidate},'interventions':0}))\n")
        self.assertEqual(code, 0)
        self.assertEqual(report["rounds"][0]["decision"], "retain")
        self.assertIn("Test evidence marker.", (self.out / report["retained"] / self.target).read_text())
        self.assertEqual((self.repo / self.target).read_bytes(), original)
        trials = json.loads((self.out / "round-1/trials.json").read_text())
        self.assertEqual(len(trials), 6)
        self.assertEqual(set(trials[0]["result"]["evidence_sha256"]), {"trace", "oracle"})

    def test_tie_does_not_promote_a_token_saving(self):
        code, report = self.execute(
            "Path(sys.argv[2]).write_text(json.dumps({'checks':{'accept':True},'interventions':0,'tokens':1 if candidate else 100}))\n")
        self.assertEqual(code, 0)
        self.assertEqual(report["rounds"][0]["decision"], "tie")
        self.assertEqual(report["retained"], "baseline")

    def test_locked_evaluator_tampering_blocks_retention(self):
        code, report = self.execute(
            "Path(__file__).write_text('modified')\nPath(sys.argv[2]).write_text(json.dumps({'checks':{'accept':True},'interventions':0}))\n")
        self.assertEqual(code, 2)
        self.assertEqual(report["status"], "unknown")
        self.assertNotIn("retained", report)

    def test_malformed_acceptance_is_unknown(self):
        code, report = self.execute(
            "Path(sys.argv[2]).write_text(json.dumps({'checks':{'accept':None},'interventions':0}))\n")
        self.assertEqual(code, 2)
        self.assertEqual(report["status"], "unknown")

    def test_regression_and_intervention_increase_are_rejected(self):
        passed = {"checks": {"accept": True}, "interventions": 0}
        failed = {"checks": {"accept": False}, "interventions": 0}
        extra = {"checks": {"accept": True}, "interventions": 1}
        self.assertEqual(evolution.decide({("x", 0): (passed, failed)}), "reject")
        self.assertEqual(evolution.decide({("x", 0): (failed, extra)}), "reject")
        self.assertEqual(evolution.decide({("x", 0): (failed, passed), ("x", 1): (passed, passed)}), "tie")

    def test_second_round_keeps_previously_retained_baseline_on_tie(self):
        self.plan["rounds"] = 2
        code, report = self.execute(
            "Path(sys.argv[2]).write_text(json.dumps({'checks':{'accept':candidate},'interventions':0}))\n")
        self.assertEqual(code, 0)
        self.assertEqual([round["decision"] for round in report["rounds"]], ["retain", "tie"])
        self.assertEqual(report["retained"], "round-1/candidate")

    def test_missing_evidence_file_is_not_a_pass(self):
        with self.assertRaises(OSError):
            evolution.score({"checks": {"accept": True}, "interventions": 0,
                             "evidence": {"trace": "missing.jsonl", "oracle": "missing.json"}},
                            ["accept"], self.root)

    def test_critical_skills_are_protected(self):
        self.plan["target"] = ".claude/skills/verify-everything/SKILL.md"
        with self.assertRaises(ValueError):
            evolution.validate_plan(self.plan)
