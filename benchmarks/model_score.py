"""Offline checks and scoring for multi-model answer panels."""
import argparse
import json
from pathlib import Path
import runpy
import tempfile

from model_panel import ARMS, BASE, DIR, HERE, MODELS, NEW, OPTIONS, PREFIX, cases, git, jobs


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("Duplicate ID")
    return dict(pairs)


def decode(raw, start):
    ids = [str(i) for i in range(start, start+8)]
    try:
        values = json.loads(raw, object_pairs_hook=unique)
        if (isinstance(values, dict) and set(values) == set(ids)
                and all(type(v) is bool for v in values.values())):
            return [values[i] for i in ids]
    except ValueError:
        pass
    return [None]*8


def read(folder, model, verify=False):
    rows = [json.loads(line) for line in (folder / (model+".jsonl")).read_text().splitlines()]
    expected = list(key for key, _, _ in jobs()) if verify else [
        dict(arm=arm, start=i) for arm in ARMS for i in range(1, 33, 8)]
    meta = rows[0]["meta"]
    if meta["model"] != MODELS[model] or (model != "claude" and meta["options"] != OPTIONS):
        raise ValueError("Wrong provider settings")
    arms = {arm: [] for arm in ARMS}
    for row, key in zip(rows, expected, strict=True):
        if row["meta"] != meta or any(row[k] != v for k, v in key.items()):
            raise ValueError("Mismatched trial")
        arms[row["arm"]].extend(decode(row["raw"], row["start"]))
    return arms


def grade(values, score):
    bank = cases()
    results, panels = [], {}
    for i, ((name, answer, urls, gold), decision) in enumerate(zip(bank, values, strict=True), 1):
        base = dict(panel=name, engine="demo", mode="fixture", locale="en-US", segment="discovery")
        hosts = [name.lower()+".example"]
        group = panels.setdefault(name, dict(rows=[], gold=0, base=base))
        group["gold"] += int(gold[1])
        actual = "???"
        if decision is not None:
            row = dict(base, id=str(i), status="ok", answer=answer, links=urls.split(),
                       picks=[name] if decision else [])
            try:
                item, = score([json.dumps(row)], hosts, [name])
                actual = "".join(str(item[k]["count"]) for k in ("named", "recommended", "linked"))
                group["rows"].append(row)
            except ValueError:
                pass
        results.append(actual)
    rates = {}
    for name, group in panels.items():
        rows = group["rows"]
        if len(rows) != 8:
            rates[name] = None
            continue
        rows.append(dict(group["base"], id="miss", status="timeout"))
        panel, = score(map(json.dumps, rows), [name.lower()+".example"], [name])
        if (panel["successful"], panel["attempts"], panel["failures"]["timeout"]) != (8, 9, 1):
            raise ValueError("Wrong panel denominator")
        rates[name] = panel["recommended"]["rate"]
    return dict(triples=results, rates=rates)


def replay(folder):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "calculator.py"
        path.write_text(git(HERE, NEW, PREFIX+"scripts/score_visibility.py"))
        if path.read_text() != git(HERE, BASE, PREFIX+"scripts/score_visibility.py"):
            raise ValueError("Calculator changed")
        score = runpy.run_path(str(path))["score"]
        return {model: {arm: grade(values, score) for arm, values in read(folder, model, True).items()}
                for model in MODELS}


def render(data):
    bank = cases()
    names = sorted({r[0] for r in bank})
    truth = [r[3] for r in bank]
    lines = ["# AI visibility across models", "",
             "One pass on 32 synthetic answers per model and condition. The target is 29/32 exact for each model. "
             "All arms use the same calculator for literal names, link ownership and rates. The basic arm only asks whether the assistant recommends the target. "
             f"The [previous](https://github.com/ethanplusai/skills/tree/{BASE}) and [revised](https://github.com/ethanplusai/skills/tree/{NEW}) arms add their respective advice instructions.", "",
             "| Model | Advice instructions | Exact triples | Real picks found | False picks | Invalid | Non-exact case IDs |",
             "| --- | --- | ---: | ---: | ---: | ---: | --- |"]
    rates = ["", "## Reported recommendation rates", "",
             "Each brand has eight answers and one timeout. One wrong decision shifts the rate by 12.5 percentage points. Incomplete panels are withheld.", "",
             "| Model | Instructions | " + " | ".join(names) + " |", "| --- | --- |" + " ---: |"*len(names),
             "| Key | Reviewed | " + " | ".join(f"{sum(int(k[1]) for t,_,_,k in bank if t == name)/8:.1%}" for name in names)+" |"]
    for model, label in MODELS.items():
        for arm in ARMS:
            record = data[model][arm]
            actual = record["triples"]
            wrong = [str(i) for i, (a, b) in enumerate(zip(actual, truth, strict=True), 1) if a != b]
            tp = sum(a[1] == b[1] == "1" for a,b in zip(actual, truth))
            fp = sum(a[1] == "1" and b[1] == "0" for a,b in zip(actual, truth))
            hits = 32-len(wrong)
            lines.append(f"| {label} | {arm} | {hits}/32 ({hits/32:.1%}) | {tp}/16 | {fp} | "
                         f"{actual.count('???')} | {', '.join(wrong) or 'None'} |")
            cells = ["Withheld" if v is None else f"{v:.1%}" for v in (record["rates"][n] for n in names)]
            rates.append(f"| {label} | {arm} | " + " | ".join(cells)+" |")
    rates += ["", "## Exploratory second review", "",
              "After seeing the results we tested a review rule using the same outputs. "
              "Flag any disagreement or invalid result between previous and revised. The [skill](https://github.com/ethanplusai/skills/tree/874d66e) retains the previous question first. "
              "A shared error still needs human review. No human corrections are counted.", "",
              "| Model | Flagged for review | Previous errors caught | Errors outside queue |",
              "| --- | ---: | ---: | ---: |"]
    for model, label in MODELS.items():
        left, right = (data[model][arm]["triples"] for arm in ARMS[1:])
        queue = {i for i, (a,b) in enumerate(zip(left,right)) if a != b or a == "???"}
        errors = {i for i, (a,b) in enumerate(zip(left,truth)) if a != b}
        rates.append(f"| {label} | {len(queue)}/32 | {len(queue & errors)} of {len(errors)} | {len(errors - queue)} |")
    lines += rates + ["", "## Interpretation and replay", "",
             "A decision requires correct mention, positive advice and owned link. Invalid decisions include picks absent from the prose. "
             "The two local models use Ollama with constrained JSON. Claude Code uses the authenticated default model with tools disabled and its own sampling defaults. "
             "Compare conditions within each model. The same author wrote cases and instructions. This isolates one classification step and does not measure live search visibility or general SEO performance.", "",
             "[Protocol](design.md) · [Cases](cases.txt) · [Qwen](qwen.jsonl) · [Andy](andy.jsonl) · [Claude](claude.jsonl) · [Scores](scores.json)", "",
             "Fetch the two commit snapshots, then replay without inference. For fresh inference use a new directory. Claude uses subscription capacity.", "",
             "```sh", "python3 benchmarks/model_score.py --verify benchmarks/visibility-models",
             'work=$(mktemp -d)', 'for provider in qwen andy claude; do python3 benchmarks/model_panel.py "$provider" "$work"; done',
             'python3 benchmarks/model_score.py "$work"', "```"]
    return "\n".join(lines)+"\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    data = replay(args.folder)
    for name, value in [("scores.json", json.dumps(data, indent=2)+"\n"), ("README.md", render(data))]:
        path = args.folder / name
        if args.verify:
            if path.read_text() != value:
                raise ValueError(f"Stale {name}")
        else:
            path.write_text(value)
