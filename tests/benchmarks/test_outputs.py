"""Offline draft coverage and executable-evidence regression checks."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
# Keep the original denominators fixed. Later suites have their own prompts.
SPECIALISTS = {
    name
    for suite in ("seo-family", "blender-loops")
    for name in json.loads((ROOT / "benchmarks" / suite / "tasks.json").read_text())
}
sys.path.insert(0, str(ROOT / "benchmarks"))
import output_checks as review


class Outputs(unittest.TestCase):
    def test_complete_pairs(self):
        pairs = review.records(review.DIR)
        names = {p.parent.name for p in (ROOT/"skills").glob("*/SKILL.md")}
        self.assertEqual({p["skill"] for p in pairs} | SPECIALISTS, names | {"design-taste", "anywhere"})
        self.assertEqual(len({p["id"] for p in pairs}), 18)
        page = review.build(review.DIR)
        self.assertNotIn("/*DATA*/", page)
        self.assertNotIn("<skill-dir>", page)
        for p in pairs:
            if p["id"] in ("watch-claude", "isolate-claude"):
                command = ("watch.mjs --id w8 --timeout 60" if p["skill"] == "conductor-watch"
                           else "worktree.mjs --repo /tmp/demo --slug receipts --no-start")
                self.assertIn(command, p["guided"])
                self.assertNotIn(command, p["baseline"])

    def test_reject_missing_draft(self):
        with tempfile.TemporaryDirectory() as d:
            for name in review.MODELS:
                file = name+".jsonl"
                rows = (review.DIR/file).read_text().splitlines()
                if name == "claude":
                    rows.pop()
                (Path(d)/file).write_text("\n".join(rows))
            with self.assertRaises(KeyError):
                review.records(Path(d))

    def test_invalid_denominator(self):
        data = json.loads((review.DIR/"evidence.json").read_text())
        data["visibility"]["recommended"]["rate"] = .25
        with self.assertRaises(ValueError):
            review.check(data)
