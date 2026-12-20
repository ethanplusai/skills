"""Keep film expectations specific to each brief and preserve the reusable rubric."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]


class BlenderTrial(unittest.TestCase):
    def test_briefs_and_protocol(self):
        manifest = ROOT / "benchmarks/blender/tasks.json"
        trial = json.loads(manifest.read_text())["blender"]
        protocol = (ROOT / trial["protocol"]).read_text()
        briefs = trial["briefs"]
        self.assertEqual(len(briefs), len({item["id"] for item in briefs}))
        self.assertEqual({b["kind"] for b in briefs}, {"still", "shot", "sequence"})
        for item in briefs:
            with self.subTest(case=item["id"]):
                self.assertIn(item["prompt"], protocol)
                self.assertTrue(item["check"].strip())
                self.assertEqual(len(item["size"]), 2)
                self.assertGreater(min(item["size"]), 0)
                if item["kind"] == "still":
                    self.assertFalse({"frames", "fps", "audio"} & item.keys())
                else:
                    self.assertEqual(item["frames"] / item["fps"],
                                     6 if item["kind"] == "shot" else 12)
                    self.assertTrue(item["audio"])
        self.assertEqual(len(set(trial["dimensions"])), 6)
        for dimension in trial["dimensions"]:
            self.assertIn(f"| {dimension} |", protocol)
