"""Generate one offline HTML file from a validated benchmark directory."""
from pathlib import Path
import argparse
import json

from bench import HERE, cases, trial
from score import read_rows, render


def build(folder):
    report = render(folder)
    bank = {c["id"]: c for c in cases(HERE / "cases.txt")}
    config = json.loads((folder / "run.json").read_text())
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
    data = json.dumps({"cases": records, "config": config, "report": report}, ensure_ascii=False).replace("<", "\\u003c")
    return (HERE / "dashboard.html").read_text().replace("/*DATA*/", data)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("directory", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    args.output.write_text(build(args.directory))
