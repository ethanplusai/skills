"""Binary description matching. No tools or underlying skills execute."""
import json
from pathlib import Path
import argparse
from bench import HERE, ARMS, HEAD, MODEL, OPTIONS, guide, api, digest


def probes():
    for line in (HERE / "routing.txt").read_text().splitlines():
        if line and not line.startswith("#"):
            skill, yes, no = line.split("|")
            yield skill, yes, no


def route_prompt(text, question, rep):
    labels = ("use", "skip") if rep != 2 else ("skip", "use")
    prompt = ("Should the following skill be invoked for the given request? Return only a letter.\n"
              + text.split("---\n", 2)[1] + "\nRequest: " + question +
              f"\nA. {labels[0]}\nB. {labels[1]}")
    return prompt, "AB"[labels.index("use")]


def evaluate(links, directory, current=HEAD):
    run = json.loads((directory / "run.json").read_text())
    live = next(m for m in api("tags")["models"] if m["name"] == MODEL)
    if live["digest"] != run["weights"] or current != run["candidate"] or api("version")["version"] != run["runtime"]:
        raise ValueError("Runtime or source mismatch")
    path = directory / "routing.jsonl"
    done = set()
    if path.exists():
        for line in path.read_text().splitlines():
            row = json.loads(line)
            done.add((row["skill"], row["arm"], row["positive"], row["repeat"]))
    with path.open("a", buffering=1) as f:
        for skill, yes, no in probes():
            for arm in ARMS[1:]:
                context = guide(dict(skill=skill, ref=[]), arm, current, links)
                for positive, question in [(True, yes), (False, no)]:
                    for rep in range(1, 4):
                        if (skill, arm, positive, rep) in done:
                            continue
                        prompt, use = route_prompt(context, question, rep)
                        reply = api("generate", dict(model=MODEL, prompt=prompt, think=False, stream=False,
                                    format={"type": "string", "enum": ["A", "B"]},
                                    options=dict(OPTIONS, seed=rep)))
                        answer = json.loads(reply["response"])
                        if answer not in ["A", "B"] or reply["done_reason"] != "stop":
                            raise ValueError("Invalid route response")
                        f.write(json.dumps(dict(skill=skill, arm=arm, positive=positive, repeat=rep,
                                                prompt=digest(prompt), use=use, answer=answer)) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("output", type=Path)
    p.add_argument("--links", type=Path, required=True)
    p.add_argument("--candidate", default=HEAD)
    args = p.parse_args()
    evaluate(args.links, args.output, args.candidate)
