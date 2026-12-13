"""Check and report the matched AI visibility comparison separately from the first release."""
import argparse
import json
from pathlib import Path

from bench import ARMS, HEAD, HERE, trial
from score import bounds, check, pct, read_rows, validate
from visibility_run import FOLDER, REVISION, visibility_cases


def render(folder, verify=False):
    bank = visibility_cases()
    meta = json.loads((folder / "run.json").read_text())
    initial = json.loads((HERE / "results/run.json").read_text())
    for key in ("runtime", "weights", "model", "options", "instruction", "repeats"):
        check(meta[key] == initial[key], f"Changed setting: {key}")
    check(meta["published"] == HEAD and meta["candidate"] == REVISION, "Wrong revisions")
    check(meta["cases"] == [c["id"] for c in bank], "Unexpected cases")
    matrix = validate(bank, read_rows(folder / "trials.jsonl"), 3, REVISION, baseline=HEAD, verify=verify)
    scores = {k: sum(r["answer"] == r["correct"] for r in v.values()) for k, v in matrix.items()}
    lines = ["# AI visibility follow-up", "",
             "Same local Qwen3 8B, three shuffled presentations per question, no tools. "
             "The previous guide is [a8498a0](https://github.com/ethanplusai/skills/tree/a8498a0) "
             "and the revision is [ad37794](https://github.com/ethanplusai/skills/tree/ad37794). "
             "The raw label `published` means the previous PR snapshot here.", "",
             "We used the original four questions during revision. The sixteen [additional questions](fresh.txt) "
             "were frozen before editing and first run after the revision. The same author wrote the questions "
             "and the changes. Treat the results as diagnostic, without generalizing to production citations.", "",
             "| Group | No guide | Previous | Revised | Change vs previous (pp) | 95% paired interval (pp) |",
             "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for label, group in [("Original", bank[:4]), ("Additional", bank[4:]), ("Combined", bank)]:
        n = 3*len(group)
        totals = [sum(scores[c["id"], arm] for c in group) for arm in ARMS]
        cells = [f"{t}/{n} ({pct(t/n)})" for t in totals]
        differences = [(scores[c["id"], "candidate"]-scores[c["id"], "published"])/3 for c in group]
        lines.append(f"| {label} | " + " | ".join(cells) +
                     f" | {(totals[2]-totals[1])*100/n:+.1f} | {bounds(differences)} |")
    lines += ["", "Intervals resample questions, keeping each three-attempt set together. "
              "The panel calculator has its own executable tests. The model only saw the entry point and AI visibility guide.", "",
              "## Evidence by question", "", "Each score is out of three. Expand the raw records to inspect the shuffled answer letters.", "",
              "| Case | Question | Key | Previous | Revised | Incorrect revised choices |",
              "| --- | --- | --- | ---: | ---: | --- |"]
    for case in bank:
        key = case["id"]
        misses = []
        for rep, r in matrix[key, "candidate"].items():
            if r["answer"] != r["correct"]:
                prompt = trial(case, rep, "")[0]
                misses.append(prompt.splitlines()[-4:]["ABCD".index(r["answer"])][3:])
        lines.append(f"| {key} | {case['question']} | {case['answers'][0]} | {scores[key, 'published']} "
                     f"| {scores[key, 'candidate']} | {', '.join(misses) or 'None'} |")
    lines += ["", "[Settings](run.json) · [All trials](trials.jsonl) · [Original scorecard](../results/README.md)", "",
              "## Reproduce", "", "Use the [same local setup](../README.md). Fetch the PR history if the snapshots are missing.", "",
              "```sh", 'work=$(mktemp -d)', 'python3 benchmarks/visibility_run.py "$work"',
              'python3 benchmarks/visibility_score.py "$work" --verify', "```"]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", nargs="?", type=Path, default=FOLDER)
    p.add_argument("--verify", action="store_true", help="Verify all prompts against both Git snapshots")
    args = p.parse_args()
    (args.folder / "README.md").write_text(render(args.folder, args.verify))
