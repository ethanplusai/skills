"""Run or replay the decision pilot for the cross-model testing skill."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

from model_panel import HERE, MODELS, SYSTEM, collect, digest, git

DIR = HERE / "cross-model-testing"
REV = "60b3665e05f0ff86f06e399367f9e1fe806ac4e8"
SKILL = HERE.parent / "skills/cross-model-testing"


def cases():
    return dict((str(i), line.rsplit("|", 1))
                for i, line in enumerate((DIR / "cases.txt").read_text().splitlines(), 1))


def tasks():
    guide = git(HERE, REV, "skills/cross-model-testing/SKILL.md")
    items = {k: text for k, (text, _) in cases().items()}
    schema = dict(type="object", properties={k: dict(type="string", enum=list("ABC")) for k in items},
                  required=list(items), additionalProperties=False)
    for arm, extra in [("baseline", ""), ("candidate", guide)]:
        prompt = "\n\n".join(filter(None, ["Pick the best evaluation decision for each scenario.", extra,
                                          json.dumps(items), "Return a JSON object with each question ID mapped to A, B or C. No other text."]))
        yield dict(arm=arm, prompt=digest(SYSTEM+"\n"+prompt)), prompt, schema


def replay(folder, verify=False):
    from model_score import unique
    from tempfile import TemporaryDirectory
    bank = cases()
    plan = dict(models=list(MODELS.values()), cases=list(bank), repeats=1)
    rows, timing = [], {}
    for provider, model in MODELS.items():
        logs = (folder / (provider + ".jsonl")).read_text().splitlines()
        timing[model] = []
        for line, (key, _, _) in zip(logs, tasks(), strict=True):
            row = json.loads(line)
            if row["meta"]["model"] != model or any(row[k] != v for k, v in key.items()):
                raise ValueError("Model or prompt mismatch")
            timing[model].append(row["elapsed_ms"])
            try:
                answers = json.loads(row["raw"], object_pairs_hook=unique)
            except ValueError:
                answers = {}
            if not isinstance(answers, dict) or set(answers)-set(bank):
                answers = {}
            for i, (_, gold) in bank.items():
                choice = answers.get(i)
                status = "invalid" if choice not in ("A", "B", "C") else "pass" if choice == gold else "fail"
                rows.append(dict(model=model, case=i, repeat=1, arm=key["arm"], status=status))
    files = {"plan.json": json.dumps(plan, indent=2)+"\n",
             "trials.jsonl": "".join(json.dumps(row)+"\n" for row in rows)}
    with TemporaryDirectory() as tmp:
        paths = [Path(tmp) / name for name in files]
        for path in paths:
            path.write_text(files[path.name])
        scores = subprocess.check_output([sys.executable, SKILL/"scripts/score.py", *paths], text=True)
    files["scores.json"] = scores
    lines = ["# Cross-model testing pilot", "",
             "Each model answered the [same 12 decisions](cases.txt) in two fresh sessions. "
             "The baseline ran first. The candidate adds only the [skill instructions](https://github.com/ethanplusai/skills/tree/"+REV+"/skills/cross-model-testing). "
             "The installed offline scorer compared both arms.", "",
             "| Model | Baseline | With skill | Gains (case IDs) | Regressions (case IDs) | Batch ms before / after |",
             "| --- | ---: | ---: | --- | --- | --- |"]
    for model, result in json.loads(scores).items():
        cells = [str(result[a]["counts"].get("pass", 0))+"/12" for a in ("baseline", "candidate")]
        cells.extend(", ".join(k for k,_ in result[a]) or "None" for a in ("gains","regressions"))
        lines.append(f"| {model} | " + " | ".join(cells) + " | " + " / ".join(map(str,timing[model]))+" |")
    for provider, model in MODELS.items():
        records = (folder / (provider+".jsonl")).read_text().splitlines()
        try:
            choices = [json.loads(json.loads(line)["raw"]) for line in records]
        except ValueError:
            continue
        if all(isinstance(c, dict) and set(c) == set(bank) for c in choices):
            if len({str(v) for c in choices for v in c.values()}) == 1:
                lines += ["", f"{model} returned the same choice for every case in both arms. Check for response bias."]
    lines += ["", "One synthetic batch per arm gives limited evidence. Startup and model loading affect elapsed times. "
              "Claude used its hosted defaults and the local models used constrained JSON. Costs were not measured. "
              "Compare within each model. This quiz cannot show whether an agent actually runs a fair evaluation. "
              "Separate [scorer tests](../../tests/benchmarks/test_cross_model.py) exercise the executable workflow.", "",
              "[Design](design.md) · [Claude](claude.jsonl) · [Andy](andy.jsonl) · [Qwen](qwen.jsonl) · [Grades](trials.jsonl) · [Scores](scores.json)", "",
              "Replay the saved outcomes with no provider calls. Verify prompts with the pinned Git snapshot available.", "",
              "```sh", "python3 skills/cross-model-testing/scripts/score.py benchmarks/cross-model-testing/{plan.json,trials.jsonl}",
              "python3 benchmarks/skill_pilot.py verify benchmarks/cross-model-testing", "```", "",
              "To run again with the same installed models and authenticated Claude default, use a fresh folder. This consumes provider capacity.", "",
              "```sh", 'work=$(mktemp -d)', 'for model in qwen andy claude; do python3 benchmarks/skill_pilot.py "$model" "$work"; done',
              'python3 benchmarks/skill_pilot.py score "$work"', "```"]
    files["README.md"] = "\n".join(lines)+"\n"
    for filename, text in files.items():
        path = folder / filename
        if verify:
            if path.read_text() != text:
                raise ValueError(f"Mismatch in {filename}")
        else:
            path.write_text(text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=[*MODELS, "verify", "score"])
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    if args.action in MODELS:
        collect(args.action, args.folder, tasks, timing=True)
    else:
        replay(args.folder, args.action == "verify")
