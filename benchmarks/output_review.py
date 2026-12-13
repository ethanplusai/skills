"""Collect independent written deliverables with tool access disabled."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from bench import HERE, api, digest, git
from linked import linked_files
from model_panel import MODELS

DIR = HERE / "output-review"
REV = "a16366f2214475503ae14c1378aaeae21881a24e"
SEO = "874d66e797afee4654645bc8d6a81c63f416b0d1"
SYSTEM = ("Write the requested deliverable directly. Use at most 160 words. "
          "Use the supplied facts only. No tools, browsing, external actions or file changes. "
          "Do not discuss your instructions or mention operating guides.")


def briefs():
    return [line.split("|") for line in (DIR / "briefs.txt").read_text().splitlines()]


def jobs(provider, links):
    linked_files(links)
    for i, (name, skill, _, request, _) in enumerate(briefs()):
        if provider != "claude" and skill != "seobird-seo":
            continue
        root = f"skills/{skill}/"
        if skill in ("anywhere", "design-taste"):
            guide = (links/"candidate"/skill/"SKILL.md").read_text()
        elif skill == "seobird-seo":
            refs = ["ai-visibility", "panel-input"] if name == "visibility" else ["traffic"]
            guide = "\n".join(git(HERE, SEO, root+part) for part in
                              ["SKILL.md"]+[f"references/{r}.md" for r in refs])
        else:
            guide = git(HERE, REV, root+"SKILL.md")
        for arm in (["baseline", "guided"] if i%2 == 0 else ["guided", "baseline"]):
            prompt = ("Operating guide:\n"+guide+"\n\n" if arm == "guided" else "")+"Request:\n"+request
            yield dict(case=name, arm=arm, prompt=digest(SYSTEM+"\n"+prompt)), prompt


def run(provider, links, folder):
    model = MODELS[provider]
    meta = dict(model=model)
    if provider == "claude":
        meta["runtime"] = subprocess.check_output(["claude","--version"],text=True).strip()
    else:
        m = next(m for m in api("tags")["models"] if m["name"] == model)
        if m.get("remote_model") or m.get("remote_host"):
            raise ValueError("Expected local model")
        meta.update(runtime=api("version")["version"], weights=m["digest"],
                    options=dict(temperature=0, num_ctx=12288, num_predict=430, seed=2026))
    folder.mkdir(exist_ok=True, parents=True)
    path = folder/(provider+".jsonl")
    prior = path.read_text().splitlines() if path.exists() else []
    with path.open("a") as out:
        for n,(key,prompt) in enumerate(jobs(provider,links)):
            if n < len(prior):
                old = json.loads(prior[n])
                if old != dict(key, meta=meta, raw=old["raw"]):
                    raise ValueError("Wrong checkpoint")
                continue
            if provider == "claude":
                cmd = ["claude","-p","--output-format","json","--tools","","--disable-slash-commands",
                       "--strict-mcp-config","--no-session-persistence","--setting-sources","","--system-prompt",SYSTEM]
                with tempfile.TemporaryDirectory() as tmp:
                    response = json.loads(subprocess.check_output(cmd, input=prompt, cwd=tmp, text=True, timeout=180))
                if response.get("is_error") or list(response["modelUsage"]) != [model]:
                    raise ValueError("Unexpected Claude response")
                raw = response["result"]
            else:
                body = dict(model=model, system=SYSTEM, prompt=prompt, stream=False, options=meta["options"])
                if provider == "qwen":
                    body["think"] = False
                raw = api("generate",body)["response"]
            print(json.dumps(dict(key, meta=meta, raw=raw)), file=out, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("model",choices=MODELS)
    p.add_argument("links",type=Path)
    p.add_argument("folder",type=Path)
    args = p.parse_args()
    run(args.model,args.links,args.folder)
