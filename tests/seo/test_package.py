"""Exercise the shipped SEO package outside the source tree, with no provider credentials."""

import json
import os
from pathlib import Path
import re
import subprocess
import sys

import pytest

SKILL = Path(__file__).resolve().parents[2] / "skills/seobird-seo"
RESEARCH = SKILL / "scripts/research"


def run(tmp_path, script, *args, success=True):
    result = subprocess.run(
        [sys.executable, str(SKILL / "scripts" / script), *args],
        cwd=tmp_path, capture_output=True, text=True, timeout=20,
        env={"HOME": str(tmp_path), "PATH": os.environ["PATH"], "PYTHONDONTWRITEBYTECODE": "1"},
    )
    assert (result.returncode == 0) == success, result.stderr
    return result


def test_install_and_no_provider(tmp_path):
    assert os.access(RESEARCH / "seo", os.X_OK)
    assert (RESEARCH / "doctor.py").is_file()
    status = json.loads(run(tmp_path, "research/seo", "status").stdout)
    providers = status["data"][0]["providers"]
    assert any(p["name"] == "dataforseo" and not p["configured"] for p in providers)
    missing = run(tmp_path, "research/seo", "keywords", "example query", success=False)
    assert json.loads(missing.stdout)["error"] == "no_data"
    assert not missing.stderr


def test_query_filters_match_guide(tmp_path):
    guide = (SKILL / "references/opportunities.md").read_text()
    comparison, long_query = [re.compile(p) for p in re.findall(r"`(.*?)`", guide)
                              if p.startswith(("(?i)", "^"))]
    cases = [
        ("alpha VS. beta", ["comparison"]),
        ("what can I use instead of this tool", ["long", "comparison"]),
        ("one two three four five six seven", []),
        ("one two three four five six seven eight", ["long"]),
        ("revs", []),
        ("switching from Atlas", ["comparison"]),
    ]
    csv = tmp_path / "Queries.csv"
    csv.write_text("Top queries,Clicks,Impressions,Position\n" +
                   "".join(f"{q},0,100,3\n" for q, _ in cases), encoding="utf-8-sig")
    report = json.loads(run(tmp_path, "find_queries.py", csv).stdout)
    tags = {r["query"]: r["tags"] for r in report["rows"]}
    for query, expected in cases:
        assert bool(comparison.search(query)) == ("comparison" in expected)
        assert bool(long_query.search(query)) == ("long" in expected)
        assert tags.get(query, []) == expected


def test_page_evidence_and_loss(tmp_path):
    before, after = tmp_path / "before.csv", tmp_path / "after.csv"
    header = "Top pages,Clicks,Impressions,Position\n"
    before.write_text(header + "/guide,10,100,8\n/missing,80,500,1\n/zero,0,0,\n")
    after.write_text(header + "/guide,3,60,NaN\n/zero,1,10,3\n")
    result = json.loads(run(tmp_path, "compare_pages.py", before, after).stdout)
    assert result["before_only_sample"] == ["/missing"]
    assert result["matched_click_delta"] == -6
    loss, = result["losses"]
    assert loss["position_after"] is None
    assert (loss["exposure_term"], loss["response_term"]) == (-4, -3)
    assert result["gains"][0]["ctr_before"] is None
    assert run(tmp_path, "find_queries.py", before, success=False).returncode == 2


@pytest.mark.parametrize("script", ["compare_pages.py", "find_queries.py"])
def test_reject_duplicate_rows(tmp_path, script):
    csv = tmp_path / "duplicate.csv"
    pages = script == "compare_pages.py"
    key = "Page" if pages else "Query"
    csv.write_text(f"{key},Clicks,Impressions,Position\n" + "same,5,100,9\n" * 2)
    args = [csv, csv] if pages else [csv]
    result = run(tmp_path, script, *args, success=False)
    assert "duplicate" in result.stderr and not result.stdout


def test_ai_panel_installed_example(tmp_path):
    doc = (SKILL / "references/panel-input.md").read_text()
    example = doc.split("```json\n")[1].split("```")[0]
    panel = tmp_path / "panel.jsonl"
    panel.write_text(example)
    result = run(tmp_path, "score_visibility.py", panel, "--host", "pine.example")
    group, = json.loads(result.stdout)
    assert group["successful"] == 2
    assert group["failures"]["timeout"] == 1
    assert group["named"] == {"count": 1, "rate": .5}
    assert group["recommended"]["count"] == group["linked"]["count"] == 0


def test_ai_panel_rate_regressions(tmp_path):
    base = dict(engine="demo", mode="search", segment="discovery", locale="en-US")
    single = ["https://pine.example/pricing"]
    rows = [dict(base, id=str(i), panel="sample", status="ok", named=True,
                 recommended=False, links=single if i < 6 else []) for i in range(18)]
    rows += [dict(base, id=str(i), panel="sample", status="error") for i in (18, 19)]
    rows += [dict(base, id="timeout", panel="failed", status="timeout")]
    rows += [dict(base, id=f"repeat-{i}", panel="repeat", status="ok", named=True,
                  recommended=False, links=single * i) for i in (1, 3)]
    panel = tmp_path / "evidence.jsonl"
    panel.write_text("\n".join(map(json.dumps, rows)))
    result = run(tmp_path, "score_visibility.py", panel, "--host", "pine.example")
    groups = {r["panel"]: r for r in json.loads(result.stdout)}
    assert groups["sample"]["successful"] == 18
    assert groups["sample"]["linked"] == {"count": 6, "rate": 1/3}
    assert groups["failed"]["named"]["rate"] is None
    assert groups["repeat"]["linked"]["count"] == 2


@pytest.mark.parametrize("completed,failed,named,recommended,linked,rates", [
    (25, 5, 10, 0, 5, (.4, 0, .2)),
    (50, 10, 20, 5, 0, (.4, .1, 0)),
    (0, 7, 0, 0, 0, (None, None, None)),
    (4, 0, 0, 0, 0, (0, 0, 0)),
])
def test_ai_panel_signal_rates(tmp_path, completed, failed, named, recommended, linked, rates):
    """Replay prior model errors through the installed calculator on reviewed records."""
    base = dict(panel="audit", engine="demo", mode="search", segment="discovery", locale="en-US")
    rows = [dict(base, id=str(i), status="ok", named=i < named,
                 recommended=i < recommended,
                 links=["https://pine.example/a", "https://pine.example/b"]
                 if i < linked else ["https://press.example/pine"])
            for i in range(completed)]
    rows.extend(dict(base, id=f"timeout-{i}", status="timeout") for i in range(failed))
    panel = tmp_path / "reviewed.jsonl"
    panel.write_text("\n".join(map(json.dumps, rows)))
    group, = json.loads(run(tmp_path, "score_visibility.py", panel, "--host", "pine.example").stdout)
    assert (group["attempts"], group["successful"]) == (completed + failed, completed)
    assert tuple(group[k]["rate"] for k in ("named", "recommended", "linked")) == rates


def test_text_panel_example(tmp_path):
    doc = (SKILL / "references/panel-input.md").read_text()
    panel = tmp_path / "answer.jsonl"
    panel.write_text(doc.split("## Text mode")[1].split("```json\n")[1].split("```")[0])
    for name, expected in [("Pine", [1, 0, 1]), ("Cedar", [1, 1, 0])]:
        result = run(tmp_path, "score_visibility.py", panel, "--brand", name,
                     "--host", name.lower() + ".example")
        group, = json.loads(result.stdout)
        assert [group[k]["count"] for k in ("named", "recommended", "linked")] == expected


def test_reconcile_truncated_losses(tmp_path):
    before, after = tmp_path/"before.csv", tmp_path/"after.csv"
    header = "Page,Clicks,Impressions\n"
    before.write_text(header+"/pricing,1000,10000\n/docs,500,8000\n/blog,200,5000\n/old,90,900\n")
    after.write_text(header+"/pricing,550,10000\n/docs,350,8000\n/blog,500,5000\n/new,140,1400\n")
    result = json.loads(run(tmp_path, "compare_pages.py", before, after, "--limit", "1").stdout)
    assert result["visible_click_delta"] == -250
    assert result["matched_click_delta"] == -300
    assert result["before_only_clicks"] == 90 and result["after_only_clicks"] == 140
    assert result["matched_gross_loss"] == 600 and result["matched_gross_gain"] == 300
    assert len(result["losses"]) == 1 and result["losses"][0]["share_of_matched_loss"] == .75


def test_secondary_review_holds_rates_on_disagreement(tmp_path):
    doc = (SKILL / "references/panel-input.md").read_text()
    raw = doc.split("## Text mode")[1].split("```json\n")[1].split("```")[0]
    a, b = tmp_path/"a", tmp_path/"b"
    a.write_text(raw)
    b.write_text(json.dumps(dict(json.loads(raw), picks=["Pine"])))
    args = [a, "--host", "pine.example", "--brand", "Pine", "--review-against", b]
    blocked = run(tmp_path, "score_visibility.py", *args, success=False)
    assert "review required" in blocked.stderr and not blocked.stdout
    b.write_text(raw)
    verified, = json.loads(run(tmp_path, "score_visibility.py", *args).stdout)
    assert verified["recommended"]["rate"] == 0


def test_prepare_advice_queue(tmp_path):
    base = dict(panel="demo", engine="local", mode="offline", locale="en-US", segment="discovery")
    rows = [dict(base, id=str(i), status="ok", answer=text, links=["https://pine.example"])
            for i,text in enumerate(["Pinewood is good.", "Do not use PINE.", "Try Fir Tree."])]
    rows.append(dict(base, id="3", status="timeout"))
    path = tmp_path/"raw.jsonl"
    path.write_text("\n".join(map(json.dumps,rows)))
    args = ("score_visibility.py", path, "--host", "pine.example", "--prepare-review")
    run(tmp_path, *args, success=False)
    args += ("--brand", "Pine", "--brand", "Fir Tree")
    result = run(tmp_path, *args)
    assert json.loads(result.stdout) == {
        "absent": ["0"], "failed": ["3"],
        "review": [dict(id=str(i),target=["Pine","Fir Tree"],answer=rows[i]["answer"]) for i in (1,2)]}
    run(tmp_path, *args, "--review-against", path, success=False)
    for bad in [rows[0], dict(rows[0], id="4", picks=[]),
                dict(rows[0], id="4", links=["bad"]), dict(rows[3], id="4", answer="Pine")]:
        path.write_text("\n".join(map(json.dumps,rows+[bad])))
        assert not run(tmp_path, *args, success=False).stdout
