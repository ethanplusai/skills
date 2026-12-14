"""Exercise actual resources with no sibling skills, live providers or saved credentials."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]


def install(tmp_path, name):
    external = os.environ.get("SKILL_TEST_INSTALLS")
    source = Path(external)/name/".agents/skills"/name if external else ROOT/"skills"/name
    scripts = shutil.copytree(source, tmp_path/name)/"scripts"

    def run(entry, *args, success=True):
        result = subprocess.run(["node" if entry.endswith(".mjs") else sys.executable,
                                 scripts/entry, *args], cwd=tmp_path, capture_output=True,
                                env={"HOME": str(tmp_path), "PATH": os.environ["PATH"]},
                                text=True, timeout=20)
        assert (result.returncode == 0) == success, result.stderr
        if result.stdout:
            return json.loads(result.stdout)
        assert not success
    return run


def test_resources_current():
    subprocess.run([sys.executable, ROOT/"scripts/pack-seo.py", "--check"], check=True)


def test_audit(tmp_path):
    run = install(tmp_path, "seo-audit")
    page = tmp_path/"page.html"
    page.write_text('<title>A</title><meta name="Googlebot" content="follow, NOINDEX">'
                    '<base href="/docs/"><link rel="CANONICAL" href="here">'
                    '<template><meta name="robots" content="none"></template><h1>Hi <b>there</b></h1>')
    data = run("inspect_page.py",page,"https://a.example/docs/here")
    assert data["review"] == ["googlebot excludes indexing"]
    assert data["headings"] == ["Hi there"]
    assert data["canonicals"] == ["https://a.example/docs/here"]
    run("inspect_page.py",page,"relative",success=False)


def test_pilot(tmp_path):
    run = install(tmp_path, "programmatic-seo")
    path = tmp_path/"inventory.csv"
    head = "url,task,fact,source,verified\n"
    path.write_text(head+"/a,Export,CSV,manual,2026-03-01\n/b, export ,PDF,manual,2026-02-01\n"
                    "/c,Sync,,,\n/d,Review,Audit log,manual,2026-04-01\n/e,Save,CSV,manual,2026-03-01\n")
    args = ["pilot.py",path,"--verified-since","2026-03-01"]
    rows = {r["url"]:r for r in run(*args)}
    assert rows["/d"]["decision"] == "inspect pilot"
    assert rows["/a"]["review"] == ["shared task","reused fact"]
    assert "stale evidence" in rows["/b"]["review"]
    assert rows["/c"]["review"] == ["missing evidence"]
    path.write_text(head+"/a,a,,,\n/a,b,,,\n")
    run(*args,success=False)


def test_visibility(tmp_path):
    run = install(tmp_path, "ai-visibility")
    raw = dict(id="a", panel="p", engine="demo", mode="offline", locale="en-US",
               segment="discovery", status="ok",answer="Pine is cheaper. Pick Oak.",links=["https://pine.example/"])
    path = tmp_path/"raw.jsonl"
    path.write_text(json.dumps(raw))
    args = ["score_visibility.py",path,"--brand","Pine","--host","pine.example"]
    assert run(*args,"--prepare-review")["review"] == [dict(id="a",target=["Pine"],answer=raw["answer"])]
    path.write_text(json.dumps(dict(raw,picks=["Oak"])))
    row, = run(*args)
    assert [row[k]["count"] for k in ("named","recommended","linked")] == [1,0,1]
    other = tmp_path/"other.jsonl"
    other.write_text(json.dumps(dict(raw,picks=["Pine"])))
    run(*args,"--review-against",other,success=False)


def test_query(tmp_path):
    run = install(tmp_path, "search-console")
    path = tmp_path/"q.csv"
    path.write_text("Query,Clicks,Impressions,Position\nwhich invoicing tool is better than a spreadsheet,1,100,8\n")
    data = run("find_queries.py",path)
    assert data["candidates"] == 1
    assert data["rows"][0]["tags"] == ["long","comparison","refresh"]
    path.write_text("Page,Clicks,Impressions,Position\n/a,1,2,4\n")
    run("find_queries.py",path,success=False)


def test_recovery(tmp_path):
    run = install(tmp_path, "traffic-recovery")
    head = "Page,Clicks,Impressions\n"
    (tmp_path/"a").write_text(head+"/a,100,200\n/b,40,100\n/c,0,100\n/d,40,100\n")
    (tmp_path/"b").write_text(head+"/a,10,200\n/b,10,100\n/c,60,100\n")
    report = run("compare_pages.py","a","b","--limit","1")
    assert report["losses"][0]["share_of_matched_loss"] == .75
    assert report["visible_click_delta"] == -100
    assert report["matched_click_delta"] == -60


def test_traffic(tmp_path):
    run = install(tmp_path, "first-traffic")
    head = "Query,Clicks,Impressions,Position\n"
    (tmp_path/"a").write_text(head+"".join(f"q{i},1,10,18\n" for i in range(10)))
    (tmp_path/"b").write_text(head+'q1,3,10,8\n"Pine, inc",1,4,3\n')
    report = run("first-traffic.mjs","a","b","Pine")
    assert report["prior11to30"]["observedCoverage"] == .1
    assert report["prior11to30"]["movedToTop10"] == 1
    assert report["visibleAfter"]["brand"]["clicks"] == 1
    run("first-traffic.mjs","a","b",success=False)


def test_research(tmp_path):
    run = install(tmp_path, "keyword-research")
    assert (tmp_path/"keyword-research/scripts/research/seo").stat().st_mode & 0o111
    result = run("research/seo","keywords","invoice app",success=False)
    assert result["error"] == "no_data"
