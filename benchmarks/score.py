"""Validate the full evidence matrix and render the public Markdown report."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import random
import re
from statistics import mean, median

from bench import ARMS, BASE, DESIGN, HERE, LETTERS, MEMORY, MODEL, OPTIONS, SETTINGS, cases, digest, guide, trial
from linked import linked_files
from route import probes, route_prompt


def check(ok, label):
    if not ok:
        raise ValueError(label)


def pct(x):
    return f"{100*x:.1f}%"


def interval(values):
    # Resample whole cases so three correlated permutations never count as three independent tasks.
    rng = random.Random(412)
    n = len(values)
    samples = sorted(sum(rng.choices(values, k=n))/n for _ in range(2000))
    return samples[49], samples[1949]


def bounds(values):
    low, high = interval(values)
    return f"{100*low:.1f} to {100*high:.1f}"


def validate(bank, rows, repeats, current, links=None, *, baseline=BASE, verify=False):
    lookup = {c["id"]: c for c in bank}
    check(len(lookup) == len(bank) > 0, "Duplicate or missing cases")
    by = defaultdict(dict)
    contexts = {}
    for row in rows:
        key, arm, rep = row["id"], row["arm"], row["repeat"]
        check(key in lookup and arm in ARMS and type(rep) is int and 1 <= rep <= repeats, "Unexpected trial")
        check(rep not in by[key, arm], "Duplicate trial")
        c = lookup[key]
        group = (arm, c["skill"], tuple(c["ref"]))
        if (links or verify) and group not in contexts:
            contexts[group] = guide(c, arm, current, links, baseline)
        prompt, _, correct = trial(c, rep, contexts.get(group, ""))
        check(correct == row["correct"] and row["answer"] in list(LETTERS), "Invalid grading key or response")
        check(re.fullmatch("[a-f0-9]{64}", row["prompt"]), "Invalid prompt hash")
        if links or verify or arm == "vanilla":
            check(row["prompt"] == digest(prompt), f"Prompt mismatch {key}")
        check(all(type(row[k]) is int and row[k] > 0 for k in ("tokens", "generated", "ms")), "Invalid metrics")
        check(row["tokens"] < OPTIONS["num_ctx"] - 8, "Possible truncation")
        by[key, arm][rep] = row
    check(len(by) == len(bank)*3 and all(len(v) == repeats for v in by.values()), "Incomplete matrix")
    return by


def check_routes(rows, current, links):
    expected = {}
    for skill, yes, no in probes():
        for arm in ARMS[1:]:
            text = guide(dict(skill=skill, ref=[]), arm, current, links) if links else "---\n\n---\n"
            for pos, question in [(True, yes), (False, no)]:
                for rep in range(1, 4):
                    expected[skill, arm, pos, rep] = route_prompt(text, question, rep)
    for r in rows:
        key = r["skill"], r["arm"], r["positive"], r["repeat"]
        check(key in expected, "Duplicate or unexpected route")
        prompt, use = expected.pop(key)
        check(r["use"] == use and r["answer"] in ["A", "B"], "Bad routing key")
        check(re.fullmatch("[a-f0-9]{64}", r["prompt"]), "Invalid route hash")
        if links:
            check(r["prompt"] == digest(prompt), "Route prompt mismatch")
    check(not expected, "Missing routes")


def read_rows(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def render(folder, links=None, suite=HERE / "cases.txt"):
    meta = json.loads((folder / "run.json").read_text())
    bank = [c for c in cases(suite) if c["id"] in meta["cases"]]
    check(meta["cases"] == [c["id"] for c in bank], "Suite differs from run")
    check(meta["model"] == MODEL and meta["options"] == OPTIONS and meta["instruction"] == SETTINGS
          and meta["published"] == BASE and meta["design"] == DESIGN and meta["anywhere"] == list(MEMORY),
          "Unexpected run configuration")
    check(re.fullmatch("[a-f0-9]{40}", meta["candidate"]), "Use a full commit ID")
    if links:
        linked_files(links)
    rows = read_rows(folder / "trials.jsonl")
    reps = meta["repeats"]
    check(type(reps) is int and 1 <= reps <= 10, "Invalid repeat count")
    by = validate(bank, rows, reps, meta["candidate"], links)
    skills = list(dict.fromkeys(c["skill"] for c in bank))
    scores = {k: sum(r["answer"] == r["correct"] for r in results.values()) for k, results in by.items()}

    def series(group, arm):
        return [scores[c["id"], arm]/reps for c in group]

    def difference(group, arm):
        return [x-y for x, y in zip(series(group, "candidate"), series(group, arm))]

    def summary(name, group):
        v, p, c = [mean(series(group, a)) for a in ARMS]
        return (f"| {name} | {len(group)} | {pct(v)} | {pct(p)} | {pct(c)} | "
                f"{(c-v)*100:+.1f} | {(c-p)*100:+.1f} | {bounds(difference(group, 'published'))} |")

    table = ["| Group | Cases | Vanilla | Published | Candidate | vs vanilla (pp) | vs published (pp) | 95% interval vs published (pp) |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    changed = [c for c in bank if by[c["id"], "candidate"][1]["prompt"] != by[c["id"], "published"][1]["prompt"]]
    correct = sum(scores[c["id"], "candidate"] for c in bank)
    longest = mean((len(c["answers"][0]) == max(map(len, c["answers"]))) /
                   sum(len(a) == max(map(len, c["answers"])) for a in c["answers"]) for c in bank)
    lines = [
        "# Skill decision benchmark", "",
        f"{MODEL} answered **{correct}/{len(bank)*reps}** candidate questions correctly across {len(bank)} distinct cases. "
        f"Each case ran {reps} times per condition with shuffled choices. "
        "This measures decision selection with supplied text. It does not test autonomous execution, visual quality or search rankings.", "",
        f"Published uses [`{BASE[:7]}`](https://github.com/ethanplusai/skills/tree/{BASE}). "
        f"Candidate uses [`{meta['candidate'][:7]}`](https://github.com/ethanplusai/skills/tree/{meta['candidate']}). "
        f"The prompt changed between these two conditions for {len(changed)} cases. "
        "Vanilla receives the same question without a guide.", "",
        "## Accuracy by skill", "", *table, summary("All cases", bank),
    ]
    if changed:
        lines.append(summary("Changed inputs only", changed))
    for skill in skills:
        lines.append(summary(skill, [c for c in bank if c["skill"] == skill]))
    lines += ["", f"Candidate versus vanilla, paired 95% interval in percentage points: {bounds(difference(bank, 'vanilla'))}. "
              f"Uniform guessing scores 25% in expectation. Always selecting the longest choice with random tie breaking scores {pct(longest)}. "
              "Intervals resample whole cases. Identical scores can produce zero-width intervals, especially in small groups. "
              "Public, hand-written cases do not represent all user tasks.", ""]
    seo = [c for c in bank if c["skill"] == "seobird-seo"]
    if seo:
        lines += ["## SEO decisions", "", *table]
        for topic in dict.fromkeys(c["topic"] for c in seo):
            lines.append(summary(topic, [c for c in seo if c["topic"] == topic]))
    lines += ["", "## Reliability and resources", "",
              "| Condition | Correct / trials | All repeats correct | Mixed outcomes | Mean input tokens | Mean output tokens | Median ms |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for arm in ARMS:
        trials = [r for r in rows if r["arm"] == arm]
        values = series(bank, arm)
        lines.append(f"| {arm} | {sum(r['correct']==r['answer'] for r in trials)}/{len(trials)} | "
                     f"{values.count(1)}/{len(bank)} | {sum(0 < v < 1 for v in values)} | "
                     f"{mean(r['tokens'] for r in trials):.0f} | {mean(r['generated'] for r in trials):.1f} | "
                     f"{median(r['ms'] for r in trials):.0f} |")
    lines += ["", "Ollama reports local request duration. Prefix caching, hardware and order influence timing. "
              "No metered API was used. Electricity and equipment costs were not measured.", ""]
    if (folder / "tools.json").exists():
        lines += ["## Executable checks", "",
                  "Actual programs run against synthetic files in isolated directories. Unavailable means the command did not exist in that snapshot.", "",
                  "| Task | Published | Candidate |", "| --- | --- | --- |"]
        for name, item in json.loads((folder / "tools.json").read_text()).items():
            lines.append(f"| {name} | {item['published']['status']} | {item['candidate']['status']} |")
        lines += ["", "[Inputs and checks](../tools.py) · [Expected and observed outputs](tools.json)", ""]
    if (folder / "routing.jsonl").exists():
        routing = read_rows(folder / "routing.jsonl")
        check_routes(routing, meta["candidate"], links)
        lines += ["## Description matching", "",
                  "One relevant and one nearby out-of-scope request per skill, each repeated three times. "
                  "These are binary use/skip choices, separate from the decision scores. They do not measure a host application's actual skill selection.", "",
                  "| Skill | Published hits | Candidate hits | Published false positives | Candidate false positives |",
                  "| --- | ---: | ---: | ---: | ---: |"]
        for name in ["All"] + skills:
            cells = []
            for pos in (True, False):
                for arm in ARMS[1:]:
                    subset = [r for r in routing if r["positive"] == pos and r["arm"] == arm and (name == "All" or r["skill"] == name)]
                    cells.append(f"{sum(r['answer']==r['use'] for r in subset)}/{len(subset)}")
            lines.append("| " + " | ".join([name, *cells]) + " |")
    lines += ["", "## Cases to investigate", "",
              "Every candidate miss and every change in score appears below, ordered by change and then by candidate score. "
              "Scores count correct attempts. Check the key and the distractors before editing a skill.", "",
              "| Case | Vanilla | Published | Candidate | Question |", "| --- | ---: | ---: | ---: | --- |"]
    def sort_key(c):
        _, p, a = [scores[c["id"], arm] for arm in ARMS]
        return a-p, a, c["id"]
    for case in sorted(bank, key=sort_key):
        v, p, a = [scores[case["id"], arm] for arm in ARMS]
        if a < reps or a != p:
            lines.append(f"| {case['id']} | {v} | {p} | {a} | {case['question']} |")
    lines += ["", "[Questions and keys](../cases.txt) · [Decision records](trials.jsonl) · [Run settings](run.json) · [Method](../README.md)"]
    if (folder / "routing.jsonl").exists():
        lines.append("[Routing records](routing.jsonl) · [Routing prompts](../routing.txt)")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--links", type=Path, help="Reconstruct every prompt from Git and pinned linked files")
    p.add_argument("--suite", type=Path, default=HERE / "cases.txt")
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    md = render(args.folder, args.links, args.suite)
    report = args.folder / "README.md"
    if args.check:
        check(report.read_text() == md, "Stale scorecard")
    else:
        report.write_text(md)
