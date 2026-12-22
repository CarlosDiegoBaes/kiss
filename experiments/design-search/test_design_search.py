import json
import os
import shutil
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from typing import Any

from capture import capture, preflight
from run import CAPTURES, DIMENSIONS, Reply, experiment, snapshot

FIXTURE = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Fixture only</title><style>body{margin:10px}button{display:block;margin:4px}</style>
<h1>Harbor test fixture</h1><span data-testid="alert-count"></span>
<button data-testid="filter-all">All</button><button data-testid="filter-alert">Alerts</button>
<div id="stations"></div><section data-testid="station-detail" hidden></section>
<script>
const names=['North Jetty','East Breakwater','Lighthouse Point','Outer Buoy','Ferry Basin','South Pier'];
let ack=JSON.parse(localStorage.getItem('ack')||'[]'), filter=false, selected=null;
const alerts=['North Jetty','Outer Buoy'];
const status=n=>ack.includes(n)?'acknowledged':alerts.includes(n)?'alert':'normal';
function render(){
document.querySelector('[data-testid=alert-count]').textContent=alerts.filter(n=>status(n)==='alert').length;
const stations=document.querySelector('#stations'); stations.replaceChildren();
for(const n of names.filter(n=>!filter||status(n)==='alert')){
const b=document.createElement('button'); b.dataset.testid='station'; b.dataset.station=n; b.textContent=n;
b.onclick=()=>{selected=n;render()}; stations.append(b);
}
const detail=document.querySelector('[data-testid=station-detail]'); detail.hidden=!selected;
detail.replaceChildren();
if(selected){
detail.textContent=selected+' '+status(selected)+' 2.8 m';
const trend=document.createElement('div');trend.dataset.testid='trend';trend.textContent='Synthetic history';detail.append(trend);
if(status(selected)==='alert'){const a=document.createElement('button');a.dataset.testid='acknowledge';a.textContent='Acknowledge';
a.onclick=()=>{ack.push(selected);localStorage.setItem('ack',JSON.stringify(ack));render()};detail.append(a)}
}
}
document.querySelector('[data-testid=filter-all]').onclick=()=>{filter=false;render()};
document.querySelector('[data-testid=filter-alert]').onclick=()=>{filter=true;render()};render();
</script></html>"""


class ControllerTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.calls: list[str] = []
        self.refinement_rating = 4
        self.skip_reads = False
        self.fail_candidate: str | None = None

    def invoke(
        self,
        prompt: str,
        workspace: Path,
        receipt: Path,
        cap: Decimal,
        timeout: float,
        schema: dict[str, Any] | None,
    ) -> Reply:
        self.assertGreater(cap, 0)
        self.assertGreater(timeout, 0)
        if schema:
            self.calls.append("review")
            ratings = {}
            reads: set[Path] = set()
            for folder in workspace.iterdir():
                code = (folder / "desktop.png").read_text()
                rating = {
                    "direction-1": 2,
                    "direction-2": 3,
                    "direction-3": 1,
                    "refined": self.refinement_rating,
                }[code]
                ratings[folder.name] = {
                    "dimensions": {
                        key: {
                            "rating": rating,
                            "evidence": "Observed desktop and mobile.",
                        }
                        for key in DIMENSIONS
                    },
                    "improvements": ["Improve the visual hierarchy."],
                }
                reads.update(path.resolve() for path in folder.iterdir())
            return Reply(
                {"reviews": ratings},
                Decimal("0.10"),
                frozenset() if self.skip_reads else frozenset(reads),
            )
        name = receipt.parent.name
        self.calls.append(name)
        product = workspace / "product"
        if name == "refined":
            self.assertEqual((product / "index.html").read_text(), "direction-2")
            self.assertTrue((workspace / "review-evidence/desktop.png").exists())
            self.assertIn("Improve the visual hierarchy", prompt)
        else:
            self.assertEqual(list(product.iterdir()), [])
        (product / "index.html").write_text(name)
        return Reply({}, Decimal("0.20"))

    def observe(self, product: Path, evidence: Path) -> dict[str, Any]:
        evidence.mkdir()
        name = (product / "index.html").read_text()
        for file in CAPTURES:
            (evidence / file).write_text(name)
        report = {"passed": self.fail_candidate != name}
        (evidence / "observations.json").write_text(json.dumps(report))
        return report

    def trial(self, condition: str = "search") -> dict[str, Any]:
        return experiment(
            self.root / "output",
            "Same test brief.",
            condition,
            Decimal("20"),
            60,
            self.invoke,
            self.observe,
            23,
        )

    def test_search_selects_and_refines_from_independent_products(self) -> None:
        report = self.trial()
        self.assertEqual(report["selected"], "refined")
        self.assertEqual(
            self.calls,
            [
                "direction-1",
                "direction-2",
                "direction-3",
                "review",
                "refined",
                "review",
            ],
        )
        self.assertEqual(
            (self.root / "output/selected-product/index.html").read_text(), "refined"
        )
        self.assertEqual(
            (self.root / "output/direction-2/product/index.html").read_text(),
            "direction-2",
        )
        self.assertFalse(report["incomplete"])

    def test_tied_refinement_retains_original(self) -> None:
        self.refinement_rating = 3
        self.assertEqual(self.trial()["selected"], "direction-2")

    def test_refinement_that_breaks_gate_is_not_selected(self) -> None:
        self.fail_candidate = "refined"
        self.assertEqual(self.trial()["selected"], "direction-2")
        self.assertEqual(self.calls.count("review"), 1)

    def test_review_without_actual_evidence_is_rejected(self) -> None:
        self.skip_reads = True
        report = self.trial()
        self.assertTrue(report["incomplete"])
        self.assertIsNone(report["selected"])

    def test_plain_is_single_full_brief_build(self) -> None:
        self.assertEqual(self.trial("plain")["selected"], "plain")
        self.assertEqual(self.calls, ["plain"])

    def test_candidate_failing_gates_cannot_be_selected(self) -> None:
        self.fail_candidate = "direction-3"
        report = self.trial()
        self.assertEqual(report["selected"], "refined")
        self.assertIn({"name": "direction-3", "passed": False}, report["candidates"])

    def test_unknown_or_invalid_cost_stops_before_another_call(self) -> None:
        attempted: list[Path] = []

        def invalid_cost(
            prompt: str,
            workspace: Path,
            receipt: Path,
            cap: Decimal,
            timeout: float,
            schema: dict[str, Any] | None,
        ) -> Reply:
            attempted.append(receipt)
            return Reply({}, Decimal("NaN"))

        report = experiment(
            self.root / "invalid",
            "Brief",
            "search",
            Decimal("20"),
            60,
            invalid_cost,
            self.observe,
            23,
        )
        self.assertTrue(report["incomplete"])
        self.assertIsNone(report["selected"])
        self.assertEqual(len(attempted), 1)

    def test_missing_browser_fails_preflight(self) -> None:
        with self.assertRaises(Exception):
            preflight(str(self.root / "nonexistent-chromium"))

    def test_snapshot_rejects_links(self) -> None:
        source = self.root / "product"
        source.mkdir()
        (source / "index.html").touch()
        try:
            (source / "link").symlink_to(source / "index.html")
        except (OSError, NotImplementedError):
            self.skipTest("Symbolic links unavailable.")
        with self.assertRaises(ValueError):
            snapshot(source, self.root / "copy")


@unittest.skipUnless(
    os.environ.get("KISS_BROWSER_TEST") == "1", "Opt-in actual browser smoke test"
)
class BrowserTests(unittest.TestCase):
    def test_actual_browser_captures_and_gates(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            product = root / "product"
            product.mkdir()
            (product / "index.html").write_text(FIXTURE, encoding="utf-8")
            evidence = root / "evidence"
            report = capture(
                product,
                evidence,
                os.environ.get("KISS_CHROMIUM") or shutil.which("chromium"),
            )
            self.assertTrue(report["passed"], report)
            self.assertEqual(len(report["checks"]), 13)
            self.assertTrue(
                all((evidence / file).stat().st_size > 100 for file in CAPTURES)
            )
            self.assertFalse(
                capture(product, root / "bad", "/nonexistent/chromium")["passed"]
            )
