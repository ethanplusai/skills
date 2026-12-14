"""Paired decision smoke test. Synthetic cases only, no agent tools."""
import argparse
import json
from pathlib import Path

from model_panel import HERE, MODELS, SYSTEM, collect, digest

DIR = HERE/"seo-family"
TASKS = json.loads((DIR/"tasks.json").read_text())


def jobs():
    for i, (name, (question, choices, _)) in enumerate(TASKS.items()):
        guide = (HERE.parent/"skills"/name/"SKILL.md").read_text()
        for assisted in [i%2 == 0, i%2 != 0]:
            prompt = (guide+"\n" if assisted else "") + question + "\n"
            prompt += "\n".join(f"{k}. {v}" for k,v in zip("ABC",choices))
            prompt += '\nReturn only JSON with "choice" (A, B or C) and "why" (one sentence).'
            schema = dict(type="object", properties=dict(choice=dict(type="string", enum=list("ABC")),
                          why=dict(type="string")), required=["choice","why"], additionalProperties=False)
            yield dict(skill=name, assisted=assisted, prompt=digest(SYSTEM+"\n"+prompt)),prompt,schema


def replay(folder, provider):
    trials = (folder/(provider+".jsonl")).read_text().splitlines()
    scores = [0,0]
    for line,(key,_,_) in zip(trials,jobs(),strict=True):
        row = json.loads(line)
        if row["meta"]["model"] != MODELS[provider] or any(row[k]!=v for k,v in key.items()):
            raise ValueError("Mismatched trial")
        try:
            answer = json.loads(row["raw"])
            ok = (isinstance(answer,dict) and answer.get("choice")==TASKS[key["skill"]][2]
                  and isinstance(answer.get("why"),str) and bool(answer["why"].strip()))
        except ValueError:
            ok = False
        scores[int(key["assisted"])] += int(ok)
        if not ok:
            print(provider, key["skill"], key["assisted"],row["raw"][:180])
    return scores


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder",type=Path)
    parser.add_argument("--run",choices=MODELS)
    args = parser.parse_args()
    if args.run:
        collect(args.run,args.folder,jobs,timing=True)
    else:
        for provider in MODELS:
            print(provider,replay(args.folder,provider))
