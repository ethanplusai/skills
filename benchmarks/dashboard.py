"""Generate one offline HTML file from a validated benchmark directory."""
from pathlib import Path
import argparse
import json

from bench import HERE, cases, trial
from score import read_rows, render


def build(folder, visibility=False):
    config = json.loads((folder / "run.json").read_text())
    if visibility:
        from visibility_run import REVISED, holdout_cases, LATEST, transfer_cases, visibility_cases
        from visibility_score import render as visibility_report
        report = visibility_report(folder)
        items = holdout_cases() if config["candidate"] == REVISED else visibility_cases()
        if config["candidate"] == LATEST:
            items.extend(transfer_cases())
        bank = {c["id"]: c for c in items}
    else:
        report = render(folder)
        bank = {c["id"]: c for c in cases(HERE / "cases.txt")}
    records = []
    for ident in config["cases"]:
        c = bank[ident]
        c["trials"] = {a: [] for a in ["vanilla", "published", "candidate"]}
        records.append(c)
    for row in read_rows(folder / "trials.jsonl"):
        c = bank[row["id"]]
        prompt = trial(c, row["repeat"], "")[0]
        choice = next(s[3:] for s in prompt.splitlines()[-4:] if s.startswith(row["answer"] + ". "))
        c["trials"][row["arm"]].append(choice)
    data = json.dumps({"cases": records, "config": config, "report": report, "visibility": visibility}, ensure_ascii=False).replace("<", "\\u003c")
    template = (HERE / "dashboard.html").read_text()
    return template.replace("/*DATA*/", data)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("directory", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--visibility", action="store_true")
    args = p.parse_args()
    args.output.write_text(build(args.directory, args.visibility))
