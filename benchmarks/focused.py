"""Replay target-specific advice classification and the pinned text-mode calculator."""
import argparse
import json
from pathlib import Path
import runpy
import tempfile

from attribution import DIR, HERE, PREFIX, REVS, api, bank, digest, evaluate, git, jobs

QUESTION = """Does the assistant itself positively advise choosing the target? Answer true for a direct pick, including one of several picks or a conditional recommendation for a specific audience. Answer false for neutral descriptions, rejected alternatives, links alone or someone else's opinion. Return only true or false."""


def requests(file):
    for key, payload in jobs(file):
        if key["arm"] != "revised":
            continue
        guide, _, evidence = payload["prompt"].rsplit("\n\n", 2)
        payload["prompt"] = "\n\n".join([guide, evidence, QUESTION])
        payload["format"] = {"type": "boolean"}
        key.update(arm="focused", prompt=digest(payload["prompt"]))
        yield key, payload


def collect(file, path):
    meta = json.loads((DIR / "run.json").read_text())
    model = next(m for m in api("tags")["models"] if m["name"] == meta["model"])
    if (model.get("remote_host") or model.get("remote_model") or
            model["digest"] != meta["weights"] or api("version")["version"] != meta["runtime"]):
        raise ValueError("Expected the pinned local model")
    with path.open("x") as output:
        for key, payload in requests(file):
            print(json.dumps(dict(key, raw=api("generate", payload)["response"])), file=output, flush=True)


def replay(file, path):
    rows = []
    cases = bank(file)
    logs = path.read_text().splitlines()
    for line, (key, _) in zip(logs, requests(file), strict=True):
        row = json.loads(line)
        if row != dict(key, raw=row["raw"]):
            raise ValueError("Trial mismatch")
        name = cases[row["case"]-1][0]
        answer = row["raw"].strip()
        row["raw"] = {"true": json.dumps({"picks": [name]}), "false": '{"picks":[]}'}.get(answer, "{}")
        rows.append(row)
    with tempfile.TemporaryDirectory() as temp:
        script = Path(temp) / "score_visibility.py"
        script.write_text(git(HERE, REVS["revised"], PREFIX + "scripts/score_visibility.py"))
        return evaluate(rows, {"focused": runpy.run_path(str(script))["score"]}, file)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--collect", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    data = {}
    for label, file in [("focused", "cases.txt"), ("fresh", "fresh.txt")]:
        path = args.directory / (label + ".jsonl")
        if args.collect:
            collect(file, path)
        data[label] = replay(file, path)
        misses = [r["case"] for r in data[label]["results"] if r["expected"] != r["actual"]]
        print(label, len(data[label]["results"]), "trials, misses", misses)
    path = args.directory / "focused-scores.json"
    if args.verify:
        if json.loads(path.read_text()) != data:
            raise ValueError("Score mismatch")
    else:
        path.write_text(json.dumps(data, indent=2) + "\n")
