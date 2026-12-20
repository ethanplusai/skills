"""Offline integrity of the separate film trial. No model scores are assumed."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]


class FilmTrial(unittest.TestCase):
    def test_briefs_and_protocol(self):
        manifest = ROOT / "benchmarks/blender-loops/tasks.json"
        film = json.loads(manifest.read_text())["blender-loops"]
        protocol = (ROOT / film["protocol"]).read_text()
        self.assertEqual(film["frames"], 6 * film["fps"])
        self.assertEqual(film["size"], [960, 540])
        self.assertTrue(film["audio"])
        briefs = film["briefs"]
        self.assertEqual({item["id"] for item in briefs}, {"meridian", "capillary", "crossing"})
        self.assertEqual(len(briefs), len({item["id"] for item in briefs}))
        self.assertIn(next(x["prompt"] for x in briefs if x["id"] == "meridian"), protocol)
        for item in briefs:
            self.assertTrue(item["check"].strip())
        self.assertEqual(len(set(film["dimensions"])), 6)
        for dimension in film["dimensions"]:
            self.assertIn(f"| {dimension} |", protocol)
