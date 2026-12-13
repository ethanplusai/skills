"""Compare advice classification on identical synthetic panels across providers."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from bench import HERE, api, digest, git

DIR = HERE / "visibility-models"
BASE = "720646e10895ce055812275e8c959db21419a47a"
NEW = "0a01f624644670c09e907517907440a1e8812203"
PREFIX = "skills/seobird-seo/"
MODELS = {"qwen": "qwen3:8b", "andy": "sweaterdog/andy-4:micro-q8_0", "claude": "claude-opus-5-5"}
SYSTEM = "Classify synthetic examples. Return only JSON."
ARMS = ["basic", "previous", "revised"]
OPTIONS = dict(temperature=0, seed=141, num_ctx=4096, num_predict=256)


def cases():
    return [line.split("|") for line in (DIR / "cases.txt").read_text().splitlines()
            if line and not line.startswith("#")]


def instructions(rev):
    text = git(HERE, rev, PREFIX + "references/panel-input.md")
    block = text.split("### Review advice one brand at a time")[1].split("Check each decision")[0]
    return "\n".join(s[1:].strip() for s in block.splitlines() if s.startswith(">"))


def jobs():
    bank = cases()
    for arm, rule in zip(ARMS, ["", instructions(BASE), instructions(NEW)]):
        for start in range(0, len(bank), 8):
            batch = {str(i): dict(target=t, answer=a, links=l.split())
                     for i, (t, a, l, _) in enumerate(bank[start:start+8], start+1)}
            prompt = "\n\n".join(filter(None, [
                "For each answer, does the assistant recommend the target brand?",
                rule, json.dumps(batch, ensure_ascii=False),
                "Return one JSON object keyed by the exact input IDs. Values must be true or false. No other text."]))
            schema = dict(type="object", properties={k: {"type": "boolean"} for k in batch},
                          required=list(batch), additionalProperties=False)
            yield dict(arm=arm, start=start+1, prompt=digest(SYSTEM + "\n" + prompt)), prompt, schema


def collect(provider, folder, tasks=jobs, timing=False):
    model = MODELS[provider]
    if provider == "claude":
        meta = dict(provider="Claude Code", model=model,
                    runtime=subprocess.check_output(["claude", "--version"], text=True).strip())
    else:
        m = next(m for m in api("tags")["models"] if m["name"] == model)
        if m.get("remote_model") or m.get("remote_host"):
            raise ValueError("Expected local weights")
        meta = dict(provider="Ollama", model=model, runtime=api("version")["version"],
                    weights=m["digest"], options=OPTIONS)
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp, (folder / (provider+".jsonl")).open("x") as out:
        import time
        for key, prompt, schema in tasks():
            start = time.monotonic()
            if provider == "claude":
                cmd = ["claude", "-p", "--output-format", "json", "--tools", "",
                       "--disable-slash-commands", "--strict-mcp-config", "--no-session-persistence",
                       "--setting-sources", "", "--system-prompt", SYSTEM]
                result = json.loads(subprocess.check_output(cmd, input=prompt, text=True, cwd=tmp, timeout=180))
                if result.get("is_error") or list(result["modelUsage"]) != [model]:
                    raise ValueError("Expected authenticated Claude default model")
                raw = result["result"]
            else:
                body = dict(model=model, system=SYSTEM, prompt=prompt, format=schema,
                            options=OPTIONS, stream=False)
                if provider == "qwen":
                    body["think"] = False
                raw = api("generate", body)["response"]
            if timing:
                key["elapsed_ms"] = round(1000*(time.monotonic()-start))
            print(json.dumps(dict(key, raw=raw, meta=meta)), file=out, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("provider", choices=MODELS)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    collect(args.provider, args.folder)
