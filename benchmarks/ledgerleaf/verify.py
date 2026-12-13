"""Replay Ledgerleaf checks using the pinned implementations from the validation PR."""
import argparse
from base64 import b64encode
from html.parser import HTMLParser
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
REV = "423dc10699e058fea4b156143595894890f62845"


class Hero(HTMLParser):
    def __init__(self):
        super().__init__()
        self.inside = False
        self.text = []

    def handle_starttag(self, tag, attrs):
        if tag == "div" and dict(attrs).get("class") == "inner":
            self.inside = True

    def handle_endtag(self, tag):
        if tag == "div":
            self.inside = False

    def handle_data(self, value):
        if self.inside:
            self.text.append(value)


def verify(folder):
    def run(cmd, name, *args, code=0):
        path = folder/Path(name).name
        path.write_bytes(subprocess.check_output(["git", "show", REV+":skills/"+name], cwd=HERE))
        p = subprocess.run([cmd, path, *args], cwd=folder, capture_output=True, text=True)
        if p.returncode != code:
            raise ValueError(p.stderr or p.stdout)
        return p

    hero = Hero()
    hero.feed((HERE/"index.html").read_text())
    rules = dict(required=["$12/month", "Preview duplicates"], forbidden=["guaranteed savings"])
    (folder/"rules").write_text(json.dumps(rules))
    text = " ".join(hero.text)
    for value, expected in [(text,0), (text.replace("$12/month","$120/month"),1),
                            (text+" guaranteed savings",1)]:
        (folder/"copy").write_text(value)
        run("node","on-brand/scripts/check-copy.mjs","rules","copy",code=expected)

    rows = [dict(id=str(i), panel="demo", engine="example", mode="search", locale="en-US",
                 segment="discovery", status="ok", answer=answer, links=[], picks=picks)
            for i,(answer,picks) in enumerate([("Choose Ledgerleaf.",["Ledgerleaf"]),
                                                ("Skip Ledgerleaf.",[])],1)]
    def write(name, items):
        (folder/name).write_text("\n".join(map(json.dumps,items)))
    write("first",rows)
    args = [sys.executable, "seobird-seo/scripts/score_visibility.py", "first", "--brand",
            "Ledgerleaf", "--host", "ledgerleaf.example", "--review-against", "second", "--include-ids"]
    write("second",[dict(rows[0],picks=[]),dict(rows[1],picks=["Ledgerleaf"])])
    conflict = run(*args,code=2)
    if conflict.stdout or '["1", "2"]' not in conflict.stderr:
        raise ValueError("Disputed labels should block the entire result")
    write("second",rows[::-1])
    result, = json.loads(run(*args).stdout)
    if result["answer_ids"]["recommended"] != ["1"] or result["recommended"]["rate"] != .5:
        raise ValueError("Wrong recommendation")

    # Export only the CLI and its local module tree from the pinned implementation.
    archive = subprocess.check_output(["git", "archive", REV+":skills",
                                       "launch-audit/scripts/lib", "post-launch/scripts/first-traffic.mjs"], cwd=HERE.parents[1])
    subprocess.run(["tar", "-xf", "-"], input=archive, cwd=folder, check=True)
    cli = folder/"post-launch/scripts/first-traffic.mjs"
    header = "Query,Clicks,Impressions,Position\n"
    (folder/"before").write_text(header+"Ledgerleaf,10,200,3\nrepair csv,50,400,9\nold,20,300,16")
    (folder/"after").write_text(header+"Ledgerleaf,90,400,2\nrepair csv,20,300,18\nnew,10,100,8")
    changes = json.loads(subprocess.check_output(["node",cli,"before","after","Ledgerleaf"],cwd=folder))["clickChange"]
    if (changes["brand"]["visibleClickDelta"],changes["nonBrand"]["visibleClickDelta"],
            changes["nonBrand"]["matchedClickDelta"]) != (80,-40,-30):
        raise ValueError("Traffic reconciliation failed")
    return {"copy_checks":3, "disputed_ids":["1","2"], "reviewed_ids":result["answer_ids"],
            "click_change":changes}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--standalone",type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        print(json.dumps(verify(Path(tmp)),indent=2))
    if args.standalone:
        url = "data:image/png;base64,"+b64encode((HERE/"receipts.png").read_bytes()).decode()
        args.standalone.write_text((HERE/"index.html").read_text().replace('src="receipts.png"',f'src="{url}"'))
