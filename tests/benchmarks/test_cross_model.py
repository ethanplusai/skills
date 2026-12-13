"""Exercise the installed scorer without inference or network access."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "skills/cross-model-testing"
PILOT = ROOT / "benchmarks/cross-model-testing"


class CrossModel(unittest.TestCase):
    def run_cli(self, plan, trials, expected=0, *args):
        with tempfile.TemporaryDirectory() as folder:
            a, b = Path(folder)/"plan", Path(folder)/"trials"
            a.write_text(plan)
            b.write_text(trials)
            p = subprocess.run([sys.executable, SKILL/"scripts/score.py", a, b, *args], cwd=folder,
                               capture_output=True, text=True, timeout=10)
        self.assertEqual(p.returncode, expected, p.stderr)
        if expected == 2:
            self.assertFalse(p.stdout)
            return
        return json.loads(p.stdout)

    def test_example(self):
        blocks = (SKILL/"references/scoring.md").read_text().split("```json\n")
        scores = self.run_cli(*(b.split("```")[0] for b in blocks[1:]))
        self.assertEqual(scores["local/model-a"]["gains"], [["invoice", 1]])
        self.assertEqual(scores["hosted/model-b"]["regressions"], [["invoice", 1]])
        self.assertEqual(scores["hosted/model-b"]["candidate"]["completion"], 0)

    def test_pilot(self):
        scores = self.run_cli((PILOT/"plan.json").read_text(), (PILOT/"trials.jsonl").read_text())
        self.assertEqual(scores, json.loads((PILOT/"scores.json").read_text()))
        self.assertEqual(len(scores), 3)
        for model in scores.values():
            self.assertFalse(model["unpaired"])
            self.assertEqual(model["planned_per_arm"], 12)

    def test_missing_and_invalid(self):
        plan = '{"models":["m"],"cases":["a"],"repeats":2}'
        row = dict(model="m", case="a", repeat=1, arm="baseline", status="pass")
        rows = [row, dict(row, arm="candidate", status="invalid"), dict(row, repeat=2)]
        result = self.run_cli(plan, "\n".join(map(json.dumps, rows)), 1)["m"]
        self.assertEqual(result["candidate"]["counts"], {"missing": 1, "invalid": 1})
        self.assertEqual(result["candidate"]["pass_rate"], 0)
        self.assertEqual(result["regressions"], [["a", 1]])
        self.assertEqual(result["unpaired"], [["a", 2]])
        for bad in (dict(row, repeat=True), dict(row, case="b"), dict(row, status="retry"),
                    dict(row, arm="other"), dict(row, model="new"), row):
            self.run_cli(plan, json.dumps(row)+"\n"+json.dumps(bad), 2)
        self.run_cli(plan, '{"case":"a",'+json.dumps(row)[1:], 2)
        self.run_cli(plan.replace('["a"]', '["a","a"]'), "", 2)

    def test_details_expose_shared_failures_at_equal_accuracy(self):
        plan = '{"models":["m"],"cases":["critical"],"repeats":1}'
        rows = [dict(model="m", case="critical", repeat=1, arm=arm, status=status)
                for arm, status in [("baseline", "fail"), ("candidate", "timeout")]]
        result = self.run_cli(plan, "\n".join(map(json.dumps, rows)), 0, "--details")["m"]
        self.assertFalse(result["regressions"])
        self.assertEqual(result["review"], [dict(case="critical", repeat=1, baseline="fail", candidate="timeout")])
