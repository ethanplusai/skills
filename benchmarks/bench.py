"""Run and verify fixed-choice decision trials. Python 3.10+, standard library."""
import argparse
import collections
import hashlib
import json
import re
from pathlib import Path
import random
import subprocess
import urllib.request

HERE = Path(__file__).resolve().parent
ARMS = ("vanilla", "published", "candidate")
BASE = "8ffb50d4d665ab2e0d32c33b16aae875ddb4ff63"
HEAD = "a8498a0140472e6c89fb8112c1096af2bb18ef37"
DESIGN = "4c5c664df44caba61cfd155636df9bc0cfd8bd68"
MEMORY = ("f31c9ef08522431545ce59fea0ab77b1087ef597", "fc893a9dac446d3392911a29aab1a8d7039a9ab7")
LETTERS = "ABCD"
MODEL = "qwen3:8b"
OPTIONS = dict(num_ctx=12288, num_predict=8, temperature=0.2)
SETTINGS = "Choose the single best next action given the evidence and any supplied operating guide. Return only the option letter. Do not execute anything."
ROOT = "http://127.0.0.1:11434/api/"


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def cases(file):
    group = None
    counts = collections.Counter()
    for line in file.read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        if line.startswith("@"):
            skill, topic, *ref = line[1:].split()
            group = skill, topic, ref
            continue
        question, *answers = line.split("|")
        if not group or len(set(answers)) != 4 or len(answers) != 4 or not all(x.strip() for x in [question, *answers]):
            raise ValueError(line)
        counts[skill] += 1
        yield dict(id=f"{skill}-{counts[skill]:02}", skill=skill, topic=topic,
                   ref=ref, question=question, answers=answers)


def git(repo, sha, path):
    return subprocess.check_output(["git", "-C", str(repo), "show", sha + ":" + path]).decode()


def guide(case, arm, current=HEAD, links=None, baseline=BASE):
    if arm == "vanilla":
        return ""
    skill = case["skill"]
    new = arm == "candidate"
    if skill in ("anywhere", "design-taste"):
        if not links:
            raise ValueError("Supply --links with pinned linked skill files")
        return (links / arm / skill / "SKILL.md").read_text()
    prefix = "skills/" + skill + "/"
    rev = current if new else baseline
    text = git(HERE, rev, prefix + "SKILL.md")
    for name in case["ref"]:
        if name == "first-traffic" and rev == BASE:
            continue
        text += "\n" + git(HERE, rev, prefix + "references/" + name + ".md")
    return text


def trial(case, rep, context):
    seed = int(digest(f"{case['id']}/{rep}")[:8], 16)
    order = list(range(4))
    random.Random(seed).shuffle(order)
    choices = "\n".join(f"{letter}. {case['answers'][n]}" for letter, n in zip(LETTERS, order))
    prompt = "\n\n".join(filter(None, [SETTINGS, context, case["question"], choices]))
    return prompt, seed, LETTERS[order.index(0)]


def api(route, body=None):
    req = urllib.request.Request(ROOT + route, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as response:
        return json.load(response)


def run(selected, out, current, links, repeats, baseline=BASE):
    if not all(re.fullmatch("[0-9a-f]{40}", sha) for sha in (current, baseline)):
        raise ValueError("Pass a full Git commit ID")
    if any(c["skill"] in ("design-taste", "anywhere") for c in selected):
        from linked import linked_files
        if not links:
            raise ValueError("Supply --links with the downloaded files")
        linked_files(links)
    version = api("version")["version"]
    model = next(m for m in api("tags")["models"] if m["name"] == MODEL)
    if model.get("remote_host") or model.get("remote_model"):
        raise ValueError("Requires an installed local model")
    meta = dict(model=MODEL, weights=model["digest"], runtime=version, options=OPTIONS,
                published=baseline, candidate=current, design=DESIGN, anywhere=MEMORY,
                repeats=repeats, cases=[c["id"] for c in selected], instruction=SETTINGS)
    out.mkdir(parents=True, exist_ok=True)
    config = out / "run.json"
    config_data = json.dumps(meta, indent=2) + "\n"
    if config.exists() and config.read_text() != config_data:
        raise ValueError("Use a fresh result directory when changing settings")
    config.write_text(config_data)
    log = out / "trials.jsonl"
    done = {}
    if log.exists():
        for line in log.read_text().splitlines():
            r = json.loads(line)
            ident = r["id"], r["arm"], r["repeat"]
            if ident in done:
                raise ValueError("Duplicate checkpoint")
            done[ident] = r
    groups = collections.defaultdict(list)
    for case in selected:
        groups[case["skill"], tuple(case["ref"])].append(case)
    with log.open("a", buffering=1) as f:
        for i, (key, group) in enumerate(groups.items()):
            for arm in ARMS[i % 3:] + ARMS[:i % 3]:
                context = guide(group[0], arm, current, links, baseline)
                for case in group:
                    for rep in range(1, repeats + 1):
                        prompt, seed, correct = trial(case, rep, context)
                        old = done.get((case["id"], arm, rep))
                        if old:
                            if old["prompt"] != digest(prompt) or old["correct"] != correct:
                                raise ValueError("Inputs changed since checkpoint")
                            continue
                        reply = api("generate", dict(model=MODEL, prompt=prompt, think=False, stream=False,
                                    format={"type": "string", "enum": list(LETTERS)},
                                    options=dict(OPTIONS, seed=seed)))
                        answer = json.loads(reply["response"])
                        tokens = reply["prompt_eval_count"]
                        if answer not in list(LETTERS) or reply["done_reason"] != "stop" or tokens >= OPTIONS["num_ctx"] - 8:
                            raise ValueError("Invalid answer or possible truncation")
                        row = dict(id=case["id"], arm=arm, repeat=rep, prompt=digest(prompt),
                                   answer=answer, correct=correct, tokens=tokens, generated=reply["eval_count"],
                                   ms=round(reply["total_duration"] / 1e6))
                        f.write(json.dumps(row, separators=(",", ":")) + "\n")
            print(key, len(group), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("output", type=Path)
    p.add_argument("--suite", type=Path, default=HERE / "cases.txt")
    p.add_argument("--candidate", default=HEAD)
    p.add_argument("--links", type=Path)
    p.add_argument("--skill")
    p.add_argument("--repeats", type=int, choices=range(1, 11), default=3)
    args = p.parse_args()
    selected = [c for c in cases(args.suite) if not args.skill or c["skill"] == args.skill]
    if not selected:
        p.error("No matching cases")
    run(selected, args.output, args.candidate, args.links, args.repeats)
