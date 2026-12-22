import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from typing import cast

from run import Condition, Reply, command, experiment, parse_reply, usd
from scheduler import Case, Job, evaluate, greedy, local_search, make_case, validate


class SchedulerTests(unittest.TestCase):
    def test_hand_calculated_schedule(self) -> None:
        case = Case(
            (Job(0, 0, 0, 4, 2, (5,)), Job(1, 1, 8, 12, 3, (4,))),
            machines=1,
            changeover=2,
        )
        score = evaluate(case, {"sequences": [[0, 1]]})
        self.assertEqual(
            (score.weighted_tardiness, score.makespan, score.setup_time), (8, 14, 2)
        )
        self.assertEqual(score.objective, 48)

    def test_reject_invalid_schedules(self) -> None:
        case = make_case(1)
        valid = greedy(case)
        invalid: list[object] = [
            {"sequences": valid[:-1]},
            {"sequences": [[] for _ in range(case.machines)]},
            {"sequences": [[True], [], [], []]},
            {"sequences": [[999], [], [], []]},
            {"sequences": [row + row for row in valid]},
            {"sequences": valid, "score": 0},
            None,
        ]
        for candidate in invalid:
            with self.subTest(candidate=candidate), self.assertRaises(ValueError):
                validate(case, candidate)

    def test_reference_has_headroom(self) -> None:
        for seed in (1, 2, 3, 20261222):
            case = make_case(seed)
            self.assertEqual(case, make_case(seed))
            initial = evaluate(case, {"sequences": greedy(case)}).objective
            improved = evaluate(case, {"sequences": local_search(case)}).objective
            self.assertLess(improved, initial)


class ControllerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.case = make_case(7)
        self.initial = {"sequences": greedy(self.case)}
        self.better = {"sequences": local_search(self.case)}
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.out = Path(self.temp.name) / "result"

    def run_fake(self, condition: str, replies: list[Reply]) -> dict[str, object]:
        prompts: list[str] = []
        self.prompts = prompts
        self.caps: list[Decimal] = []

        def propose(prompt: str, cap: Decimal, timeout: float, path: Path) -> Reply:
            prompts.append(prompt)
            self.caps.append(cap)
            self.assertGreater(timeout, 0)
            self.assertTrue((path / "prompt.txt").exists())
            return replies.pop(0)

        return experiment(
            self.case,
            cast(Condition, condition),
            Decimal("1.00"),
            4,
            60,
            self.out,
            propose,
        )

    def test_plain_one_call(self) -> None:
        result = self.run_fake("plain", [Reply(self.better, Decimal("0.40"))])
        self.assertEqual(self.caps, [Decimal("1.00")])
        self.assertLess(
            int(str(result["best_objective"])), int(str(result["baseline_objective"]))
        )

    def test_restarts_are_independent(self) -> None:
        result = self.run_fake("restarts", [Reply(self.initial, Decimal("0.20"))] * 4)
        self.assertEqual(len(self.prompts), 4)
        self.assertEqual(len(set(self.prompts)), 1)
        self.assertEqual(result["known_cost_usd"], "0.80")

    def test_adaptive_refines_diverges_and_stops(self) -> None:
        result = self.run_fake(
            "adaptive",
            [
                Reply(self.better, Decimal("0.20")),
                Reply(self.better, Decimal("0.20")),
                Reply(self.initial, Decimal("0.20")),
            ],
        )
        self.assertIn("Improve the best measured candidate", self.prompts[1])
        self.assertIn("substantially different", self.prompts[2])
        self.assertEqual(result["stop"], "two consecutive non-improvements")
        self.assertEqual(result["known_cost_usd"], "0.60")
        self.assertEqual(json.loads((self.out / "best.json").read_text()), self.better)

    def test_invalid_candidate_is_repaired_not_accepted(self) -> None:
        result = self.run_fake(
            "adaptive",
            [Reply(None, Decimal("0.10")), Reply(self.better, Decimal("1.00"))],
        )
        self.assertIn("previous submission was invalid", self.prompts[1])
        self.assertTrue(result["budget_overrun"])
        receipt = json.loads((self.out / "attempt-01" / "receipt.json").read_text())
        self.assertFalse(receipt["accepted"])
        self.assertIn("invalid", receipt)

    def test_unknown_cost_stops_without_claiming_success(self) -> None:
        result = self.run_fake("adaptive", [Reply(None, None, "timeout")])
        self.assertFalse(result["cost_complete"])
        self.assertEqual(result["run_error"], "timeout")
        self.assertIsNone(result["best_model_objective"])
        self.assertEqual(len(self.prompts), 1)

    def test_plain_invalid_does_not_claim_baseline_as_model_result(self) -> None:
        result = self.run_fake("plain", [Reply({"sequences": []}, Decimal("0.10"))])
        self.assertIsNone(result["best_model_objective"])
        self.assertEqual(result["best_objective"], result["baseline_objective"])

    def test_cli_contract(self) -> None:
        args = command("claude", "claude-opus-5-6", "medium", Decimal("0.50"))
        self.assertEqual(args[args.index("--tools") + 1], "")
        self.assertIn("--safe-mode", args)
        self.assertIn("--strict-mcp-config", args)
        self.assertNotIn("--dangerously-skip-permissions", args)
        output = json.dumps(
            {"is_error": False, "total_cost_usd": 0.1, "structured_output": self.better}
        )
        self.assertEqual(parse_reply(output, 0), Reply(self.better, Decimal("0.1")))
        self.assertIsNone(parse_reply("garbage", 0).cost)
        self.assertIsNotNone(parse_reply(output, 1).error)
        for invalid in (True, "NaN", "-1", float("inf")):
            with self.assertRaises(ValueError):
                usd(invalid)


if __name__ == "__main__":
    unittest.main()
