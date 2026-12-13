"""Run pinned SEO tools against synthetic evidence and build an offline blind review."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from output_review import DIR, HERE, SEO, MODELS, briefs, git, jobs


def evidence(rev=SEO, trace=False):
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)

        def call(script, *args):
            src = root / script
            src.write_text(git(HERE, rev, "skills/seobird-seo/scripts/"+script))
            return json.loads(subprocess.check_output([sys.executable, src, *args], cwd=root, text=True))

        header = "Page,Clicks,Impressions\n"
        (root/"before.csv").write_text(header+"/pricing,1000,10000\n/docs,500,8000\n/blog,200,5000\n/old,90,900\n")
        (root/"after.csv").write_text(header+"/pricing,550,10000\n/docs,350,8000\n/blog,500,5000\n/new,140,1400\n")
        traffic = call("compare_pages.py", "before.csv", "after.csv")
        base = dict(panel="launch", engine="fixture", mode="search", locale="en-US", segment="discovery")
        # Manual annotation independent of provider outputs. The calculator checks
        # mentions and destinations and computes frequencies from those annotations.
        evidence = [
            ("Buy Vale or Peak.", ["Vale","Peak"], ["press.example"]),
            ("Skip Vale, choose Peak.", ["Peak"], ["vale.example/terms"]),
            ("Vale has a trial.", [], ["docs.vale.example"]),
            ("For small teams, pick Vale.", ["Vale"], ["vale.example/a","vale.example/b"]),
            ("See this guide.", [], ["vale.example/help"]),
            ("A reviewer likes Vale. I recommend Peak.", ["Peak"], ["press.example"])]
        rows = [dict(base, id=str(i), status="ok", answer=a, picks=p,
                     links=["https://"+v for v in links]) for i,(a,p,links) in enumerate(evidence,1)]
        rows.extend(dict(base, id=str(i), status="timeout") for i in [7,8])
        (root/"answers.jsonl").write_text("\n".join(map(json.dumps, rows)))
        visibility, = call("score_visibility.py","answers.jsonl","--host","vale.example","--brand","Vale", *(["--include-ids"] if trace else []))
        return dict(visibility=visibility, traffic=traffic)


def check(data):
    v, t = data["visibility"], data["traffic"]
    if (v["successful"], v["failures"]["timeout"]) != (6,2):
        raise ValueError("Invalid cohort")
    for k, count in [("named",5), ("recommended",2), ("linked",3)]:
        if v[k] != dict(count=count, rate=count/6):
            raise ValueError(k)
    if (t["visible_totals"]["clicks_before"], t["visible_totals"]["clicks_after"],
        t["matched_click_delta"], t["losses"][0]["page"], t["losses"][0]["share_of_matched_loss"],
        t["before_only_count"], t["after_only_count"]) != (1790,1540,-300,"/pricing",.75,1,1):
        raise ValueError("Wrong traffic diagnosis")


def records(folder, links=None):
    cases = briefs()
    pairs = []
    for model, label in MODELS.items():
        rows = [json.loads(line) for line in (folder/(model+".jsonl")).read_text().splitlines()]
        if links:
            for (key,_), row in zip(jobs(model, links), rows, strict=True):
                if any(row[k] != v for k,v in key.items()):
                    raise ValueError("Unexpected prompt")
        index = {}
        for row in rows:
            key = row["case"], row["arm"]
            if (key in index or row["meta"]["model"] != label or row["meta"] != rows[0]["meta"]
                    or not isinstance(row["raw"], str) or not row["raw"].strip()):
                raise ValueError(f"Duplicate, blank or mismatched trial {key}")
            index[key] = row["raw"]
        for name, skill, title, request, rubric in cases:
            if model != "claude" and skill != "seobird-seo":
                continue
            pairs.append(dict(id=name+"-"+model, skill=skill, model=label, title=title, request=request,
                              rubric=rubric, baseline=index.pop((name,"baseline")), guided=index.pop((name,"guided"))))
        if index:
            raise ValueError("Unexpected cases")
    return sorted(pairs, key=lambda p: (p["model"] != MODELS["claude"],p["skill"] != "seobird-seo"))


def build(folder, links=None):
    data = json.loads((folder/"evidence.json").read_text())
    check(data)
    if links and evidence() != data:
        raise ValueError("Pinned tool output mismatch")
    payload = json.dumps(dict(pairs=records(folder,links), evidence=data), ensure_ascii=False)
    return (HERE/"output_review.html").read_text().replace("/*DATA*/",payload.replace("<","\\u003c"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("html", type=Path)
    parser.add_argument("--verify", type=Path, help="Directory of pinned linked skills")
    options = parser.parse_args()
    options.html.write_text(build(options.folder,options.verify))
