"""Keep the original benchmark populations separate from the focused SEO trials."""
import contextlib
import io
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"benchmarks"))
import seo_family


class Focused(unittest.TestCase):
    def test_panel(self):
        self.assertEqual(len(seo_family.TASKS), 7)
        self.assertEqual({name for name in seo_family.TASKS if (ROOT/"skills"/name/"SKILL.md").is_file()},
                         set(seo_family.TASKS))
        with contextlib.redirect_stdout(io.StringIO()):
            for model, scores in {"qwen":[5,6], "claude":[7,7], "andy":[1,3]}.items():
                self.assertEqual(seo_family.replay(seo_family.DIR, model), scores)

    def test_catalog(self):
        html = (ROOT/"docs/catalog/index.html").read_text()
        catalog = json.loads((ROOT/".claude-plugin/marketplace.json").read_text())
        names = {path.split("/")[-1] for plugin in catalog["plugins"] for path in plugin["skills"]}
        for name in names:
            self.assertEqual(html.split("const list=[")[1].split("];")[0].count("['"+name+"','"), 1, name)
