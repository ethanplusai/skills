"""Check frozen outputs, including wrong evidence that preserves headline rates."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "benchmarks"))
from acceptance_check import ROOT, validate, artifacts


class Acceptance(unittest.TestCase):
    def test_saved_outputs(self):
        artifacts()
        validate(json.loads((ROOT/"seo.json").read_text()))

    def test_wrong_credit_same_count(self):
        report = json.loads((ROOT/"seo.json").read_text())
        report["visibility"]["answer_ids"]["recommended"] = ["4", "6"]
        with self.assertRaisesRegex(ValueError, "attribution"):
            validate(report)

    def test_wrong_totals_same_delta(self):
        report = json.loads((ROOT/"seo.json").read_text())
        report["traffic"]["matched_gross_loss"] += 50
        report["traffic"]["matched_gross_gain"] += 50
        with self.assertRaisesRegex(ValueError, "reconcile"):
            validate(report)
