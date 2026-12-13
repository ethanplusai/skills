"""Paired local inference. Replay uses pinned Git blobs without network access."""
import argparse
import json
from pathlib import Path

from bench import HERE, MODEL, OPTIONS, api, digest, git

DIR = HERE / "visibility-workflow"
REVS = {"previous": "117cc6c90375d9d439fe6d5a7b87f4382e3fce40",
        "revised": "a0850d3c98d713c5977fae89e07017d9b168a685"}
PREFIX = "skills/seobird-seo/"
OPTIONS_V4 = dict(OPTIONS, num_predict=96)


def bank(file="cases.txt"):
    return [line.split("|") for line in (DIR / file).read_text().splitlines()
            if line and not line.startswith("#")]


def jobs(file="cases.txt"):
    for arm, sha in REVS.items():
        guide = "\n".join(git(HERE, sha, PREFIX + path) for path in
                          ["SKILL.md", "references/ai-visibility.md"])
        if arm == "previous":
            task = "Return named and recommended booleans for the target brand in this answer."
            fields = {k: {"type": "boolean"} for k in ("named", "recommended")}
        else:
            task = ("Return picks listing every brand the answer advises choosing, using literal "
                    "brand names from the prose. Include competitors. Use [] for no positive advice.")
            fields = {"picks": {"type": "array", "items": {"type": "string"}}}
        schema = dict(type="object", properties=fields, required=list(fields), additionalProperties=False)
        for i, (target, prose, links, _) in enumerate(bank(file), 1):
            evidence = dict(target=target, answer=prose, links=links.split())
            prompt = "\n\n".join([guide, task, json.dumps(evidence, ensure_ascii=False)])
            for rep in range(1, 4):
                seed = int(digest(f"workflow/{i}/{rep}")[:8], 16)
                key = dict(arm=arm, case=i, repeat=rep, seed=seed, prompt=digest(prompt))
                yield key, dict(model=MODEL, prompt=prompt, think=False, stream=False,
                                format=schema, options=dict(OPTIONS_V4, seed=seed))


def collect(folder):
    previous = json.loads((HERE / "visibility-v3/run.json").read_text())
    model = next(m for m in api("tags")["models"] if m["name"] == MODEL)
    if (model.get("remote_host") or model.get("remote_model") or
            model["digest"] != previous["weights"] or api("version")["version"] != previous["runtime"]):
        raise ValueError("Expected the same local model and runtime")
    folder.mkdir(parents=True, exist_ok=True)
    meta = dict(model=MODEL, weights=model["digest"], runtime=previous["runtime"],
                options=OPTIONS_V4, revisions=REVS, cases=digest((DIR / "cases.txt").read_text()))
    with (folder / "run.json").open("x") as f:
        print(json.dumps(meta, indent=2), file=f)
    with (folder / "trials.jsonl").open("x") as f:
        for key, payload in jobs():
            response = api("generate", payload)
            print(json.dumps(dict(key, raw=response["response"])), file=f, flush=True)


FLAGS = ("named", "recommended", "linked")


def read_trials(folder):
    meta = json.loads((folder / "run.json").read_text())
    prior = json.loads((HERE / "visibility-v3/run.json").read_text())
    expected = dict(model=MODEL, weights=prior["weights"], runtime=prior["runtime"],
                    options=OPTIONS_V4, revisions=REVS, cases=digest((DIR / "cases.txt").read_text()))
    if meta != expected:
        raise ValueError("Run metadata mismatch")
    rows = [json.loads(line) for line in (folder / "trials.jsonl").read_text().splitlines()]
    for row, (key, _) in zip(rows, jobs(), strict=True):
        if row != dict(key, raw=row["raw"]):
            raise ValueError("Wrong trial or prompt")
    return rows


def expected_group(base, keys):
    group = dict(base, attempts=len(keys)+1, successful=len(keys),
                 failures=dict(error=0, timeout=1, unusable=0))
    for i, flag in enumerate(FLAGS):
        n = sum(int(key[i]) for key in keys)
        group[flag] = dict(count=n, rate=n/len(keys) if keys else None)
    return group


def evaluate(rows, calculators, file="cases.txt"):
    from collections import defaultdict
    groups = defaultdict(list)
    results = []
    cases = bank(file)
    for row in rows:
        arm, i, rep = row["arm"], row["case"], row["repeat"]
        target, answer, links, key = cases[i-1]
        base = dict(panel=target, engine=MODEL, mode="fixture", locale="en-US", segment="discovery")
        host = target.lower() + ".example"
        args = ([host],) if arm == "previous" else ([host], [target])
        item = dict(base, status="ok", id=str(i), links=links.split())
        try:
            fields = json.loads(row["raw"])
            required = {"named", "recommended"} if arm == "previous" else {"picks"}
            if not isinstance(fields, dict) or set(fields) != required:
                raise ValueError("Wrong response shape")
            item.update(fields)
            if arm != "previous":
                item["answer"] = answer
            group, = calculators[arm]([json.dumps(item)], *args)
            actual = "".join(str(group[k]["count"]) for k in FLAGS)
        except ValueError:
            actual = "???"
            item = None
        results.append(dict(arm=arm, case=i, repeat=rep, expected=key, actual=actual))
        groups[arm, rep, target].append((item, key, base, args))
    panels = []
    for (arm, rep, target), items in groups.items():
        _, _, base, args = items[0]
        data = [item for item, *_ in items if item is not None]
        data.append(dict(base, status="timeout", id="timeout"))
        missing = dict(base, panel="missing")
        data.append(dict(missing, status="timeout", id="empty"))
        observed = calculators[arm](map(json.dumps, data), *args)
        expected = [expected_group(base, [x[1] for x in items]), expected_group(missing, [])]
        panels.append(dict(arm=arm, repeat=rep, target=target, correct=observed == expected))
    return dict(results=results, panels=panels)


def replay(folder):
    # Load only the two pinned project scripts, never code from a trial response.
    import runpy
    import tempfile
    rows = read_trials(folder)
    with tempfile.TemporaryDirectory() as temp:
        calculators = {}
        for arm, rev in REVS.items():
            path = Path(temp) / (arm + ".py")
            path.write_text(git(HERE, rev, PREFIX + "scripts/score_visibility.py"))
            calculators[arm] = runpy.run_path(str(path))["score"]
        return evaluate(rows, calculators)


def report(data):
    lines = ["# AI visibility from answer transcripts", "",
             "The [frozen protocol](design.md) requires 65 of 72 exact decisions. "
             "Each decision needs the correct mention, recommendation and owned link. "
             "The previous workflow asks for two booleans. The revision asks for a list of recommended names and checks literal mentions in code. Both use the installed calculator for links and rates.", "",
             "| Workflow | Exact | Mention | Recommendation | Link | Exact panels |",
             "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for arm, rev in REVS.items():
        rows = [r for r in data["results"] if r["arm"] == arm]
        panels = [p for p in data["panels"] if p["arm"] == arm]
        scores = [sum(r["actual"] == r["expected"] for r in rows)]
        scores += [sum(r["actual"][i] == r["expected"][i] for r in rows) for i in range(3)]
        cells = [f"{n}/{len(rows)} ({100*n/len(rows):.1f}%)" for n in scores]
        cells.append(f'{sum(p["correct"] for p in panels)}/{len(panels)}')
        lines.append(f"| [{arm}](https://github.com/ethanplusai/skills/tree/{rev}) | " + " | ".join(cells) + " |")
    lines += ["", "Each panel checks all counts and rates for one brand and seed, including one timeout and a companion panel with no answers. Invalid model output fails the decision and its panel. "
              "Each target occurs once, so panel checks reuse the decision evidence. Multi-answer arithmetic has separate package tests.", "",
              "These synthetic examples use explicit English names and pre-resolved destinations. "
              "One author prepared the cases and guide. Three seeds per case do not create 72 independent examples. "
              "The [70% multiple-choice result](../visibility-v3/README.md) measures a different task. No live search traffic was sampled.", "",
              "## Decisions by case", "", "Bits indicate named, recommended and linked in that order. Each column shows three runs. A question mark means the response was invalid.", "",
              "| Case | Brand | Expected | Previous | Revised |", "| --- | --- | --- | --- | --- |"]
    for i, (name, _, _, key) in enumerate(bank(), 1):
        cells = [" / ".join(r["actual"] for r in data["results"] if r["case"] == i and r["arm"] == arm)
                 for arm in REVS]
        lines.append(f"| {i} | {name} | {key} | " + " | ".join(cells) + " |")
    lines += ["", "[Cases](cases.txt) · [Settings](run.json) · [Raw responses](trials.jsonl) · [Scored data](scores.json)", "",
              "## Reproduce", "", "Fetch both pinned skills commits. Replay the saved responses offline, or run a fresh comparison using the [local setup](../README.md).", "",
              "```sh", "python3 benchmarks/attribution.py --verify benchmarks/visibility-workflow",
              'work=$(mktemp -d)', 'python3 benchmarks/attribution.py --collect "$work"', "```"]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--collect", type=Path)
    mode.add_argument("--verify", type=Path)
    mode.add_argument("--score", type=Path)
    args = parser.parse_args()
    folder = args.collect or args.verify or args.score
    if args.collect:
        collect(folder)
    data = replay(folder)
    for file, text in [("scores.json", json.dumps(data, indent=2) + "\n"), ("README.md", report(data))]:
        path = folder / file
        if args.verify:
            if path.read_text() != text:
                raise ValueError(f"Stale {file}")
        else:
            path.write_text(text)
