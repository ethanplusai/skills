"""Fast, offline checks. The local model and GitHub are never contacted in CI."""
from collections import Counter
import copy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "benchmarks"))
import bench
import score
import route


class Benchmark(unittest.TestCase):
    def setUp(self):
        self.bank = list(bench.cases(bench.HERE / "cases.txt"))
        self.results = bench.HERE / "results"

    def test_catalog_and_denominators(self):
        names = {f.parent.name for f in (ROOT / "skills").glob("*/SKILL.md")} | {"design-taste", "anywhere"}
        counts = Counter(c["skill"] for c in self.bank)
        self.assertEqual(set(counts), names)
        self.assertEqual(len(self.bank), 135)
        self.assertEqual(counts["seobird-seo"], 40)
        self.assertEqual(len({c["question"] for c in self.bank}), 135)
        self.assertEqual(Counter(s for s, _, _ in route.probes()), Counter({n: 1 for n in names}))
        self.assertLessEqual(sum(len(c["answers"][0]) == max(map(len, c["answers"])) for c in self.bank), 45)

    def test_choice_key_matches_rendered_answer(self):
        letters = Counter()
        for case in self.bank:
            for n in range(1, 4):
                prompt, seed, answer = bench.trial(case, n, "")
                self.assertEqual(prompt, bench.trial(case, n, "")[0])
                self.assertEqual((seed, answer), bench.trial(case, n, "other condition")[1:])
                self.assertIn(answer + ". " + case["answers"][0], prompt.splitlines())
                self.assertNotIn(case["id"], prompt)
                letters[answer] += 1
        self.assertEqual(set(letters), set("ABCD"))

    def test_reject_missing_duplicate_or_tampered_records(self):
        case = self.bank[0]
        prompt, _, correct = bench.trial(case, 1, "")
        rows = [dict(id=case["id"], arm=a, repeat=1, prompt=bench.digest(prompt), answer="A",
                     correct=correct, tokens=12, generated=3, ms=1) for a in bench.ARMS]
        def validate(data):
            return score.validate([case], data, 1, bench.HEAD)
        validate(rows)
        for invalid in [rows[1:], rows + rows[:1]]:
            with self.assertRaises(ValueError):
                validate(invalid)
        for field, value in [("answer", "Z"), ("correct", "X"), ("prompt", "0"*64), ("ms", -1),
                             ("tokens", 12288), ("arm", "new"), ("repeat", 2)]:
            tampered = copy.deepcopy(rows)
            tampered[0][field] = value
            with self.assertRaises(ValueError):
                validate(tampered)

    def test_paired_interval(self):
        self.assertEqual(score.interval([0.0] * 8), (0, 0))
        self.assertEqual(score.interval([1.0] * 2), (1, 1))
        low, high = score.interval([-1, 0, 1])
        self.assertLess(low, 0)
        self.assertGreater(high, 0)

    def test_complete_run(self):
        meta = json.loads((self.results / "run.json").read_text())
        self.assertEqual(meta["candidate"], bench.HEAD)
        self.assertEqual(meta["cases"], [c["id"] for c in self.bank])
        self.assertEqual(meta["repeats"], 3)
        self.assertTrue((self.results / "routing.jsonl").exists())
        self.assertEqual(score.render(self.results), (self.results / "README.md").read_text())

    def test_helper_evidence(self):
        tools = json.loads((self.results / "tools.json").read_text())
        self.assertEqual(len(tools), 8)
        for test in tools.values():
            for arm in ("published", "candidate"):
                result = test[arm]
                if result["status"] == "pass":
                    self.assertIn("observed", result)
                    self.assertEqual(result["observed"], test["expected"])
            self.assertEqual(test["candidate"]["status"], "pass")

    def test_review_fixture_arithmetic(self):
        import csv
        import re
        text = (bench.HERE / "review.md").read_text()
        before, after = [{r["Top pages"]: int(r["Clicks"]) for r in csv.DictReader(s.splitlines())}
                         for s in re.findall(r"```csv\n(.*?)```", text, re.S)]
        matched = sum(after[p] - before[p] for p in before.keys() & after.keys())
        self.assertEqual((sum(before.values()), sum(after.values()), matched), (1045, 712, -349))

    def test_dashboard_has_all_questions(self):
        import dashboard
        page = dashboard.build(self.results)
        self.assertNotIn("/*DATA*/", page)
        self.assertIn(self.bank[-1]["id"], page)
        self.assertIn("Regressions", page)

    def test_visibility_followup(self):
        import dashboard
        from visibility_score import FOLDER, render, visibility_cases
        bank = visibility_cases()
        self.assertEqual(len(bank), 20)
        self.assertEqual(len({c["question"] for c in bank}), 20)
        self.assertEqual([c["id"] for c in bank[:4]], [c["id"] for c in self.bank if c["topic"] == "ai-visibility"])
        self.assertEqual(render(FOLDER), (FOLDER / "README.md").read_text())
        self.assertIn("visibility-16", dashboard.build(FOLDER, visibility=True))

    def test_visibility_transfer(self):
        import dashboard
        from visibility_run import FOLLOWUP, FOLDER, visibility_cases, transfer_cases
        from visibility_score import render
        bank = visibility_cases() + transfer_cases()
        self.assertEqual((len(visibility_cases()), len(transfer_cases())), (20, 20))
        self.assertEqual(len({c["question"] for c in bank}), 40)
        self.assertEqual(render(FOLLOWUP), (FOLLOWUP / "README.md").read_text())
        page = dashboard.build(FOLLOWUP, visibility=True)
        self.assertIn('transfer-20', page)
        # Identical questions, prompts and grading keys on the old-guide comparisons.
        previous = {(r["id"], r["repeat"]): (r["prompt"], r["correct"])
                    for r in score.read_rows(FOLDER / "trials.jsonl") if r["arm"] == "candidate"}
        rerun = {(r["id"], r["repeat"]): (r["prompt"], r["correct"])
                 for r in score.read_rows(FOLLOWUP / "trials.jsonl")
                 if r["arm"] == "published" and not r["id"].startswith("transfer-")}
        self.assertEqual(len(previous), 60)
        self.assertEqual(previous, rerun)

    def test_visibility_holdout(self):
        import dashboard
        from visibility_run import HOLDOUT, holdout_cases, visibility_cases, transfer_cases
        from visibility_score import render
        bank = holdout_cases()
        self.assertEqual(Counter(c["topic"] for c in bank),
                         dict(panel=5, attribution=5, access=5, evidence=5))
        cases = visibility_cases() + transfer_cases() + bank
        self.assertEqual(len({c["question"] for c in cases}), 60)
        self.assertEqual(render(HOLDOUT), (HOLDOUT / "README.md").read_text())
        self.assertIn('holdout-20', dashboard.build(HOLDOUT, visibility=True))

    def test_attribution_report(self):
        import attribution as a
        folder = a.DIR
        bank = a.bank()
        self.assertEqual(len(bank), 24)
        rows = [json.loads(line) for line in (folder / "trials.jsonl").read_text().splitlines()]
        data = json.loads((folder / "scores.json").read_text())
        meta = json.loads((folder / "run.json").read_text())
        self.assertEqual(meta["cases"], bench.digest((folder / "cases.txt").read_text()))
        self.assertEqual(meta["revisions"], a.REVS)
        expected = [(arm, i, rep) for arm in a.REVS for i in range(1, 25) for rep in range(1, 4)]
        for records in (rows, data["results"]):
            self.assertEqual([(r["arm"], r["case"], r["repeat"]) for r in records], expected)
        for r in data["results"]:
            self.assertEqual(r["expected"], bank[r["case"]-1][3])
            self.assertRegex(r["actual"], r"^([01]{3}|[?]{3})$")
        self.assertEqual(len(data["panels"]), len(expected))
        self.assertEqual(a.report(data), (folder / "README.md").read_text())

    def test_attribution_rejects_invalid_model_output(self):
        import attribution as a
        for raw in ["{}", "missing", '{"picks": [], "named": true}']:
            rows = [dict(arm="revised", case=1, repeat=1, raw=raw)]
            data = a.evaluate(rows, {"revised": lambda *_: []})
            self.assertEqual(data["results"][0]["actual"], "???")
            self.assertFalse(data["panels"][0]["correct"])

    def test_focused_decisions(self):
        import attribution as a
        data = json.loads((a.DIR / "focused-scores.json").read_text())
        for name, file, size, hits in [("focused", "cases.txt", 72, 63), ("fresh", "fresh.txt", 60, 48)]:
            cases = a.bank(file)
            rows = data[name]["results"]
            self.assertEqual(len(rows), size)
            self.assertEqual(sum(r["expected"] == r["actual"] for r in rows), hits)
            self.assertEqual(sum(p["correct"] for p in data[name]["panels"]), hits)
            for row in rows:
                self.assertEqual(row["expected"], cases[row["case"]-1][-1])
