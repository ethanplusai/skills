"""Verify observed outputs without any provider request."""
from pathlib import Path
import json
import argparse

from output_checks import check, evidence

ROOT = Path(__file__).resolve().parent / "acceptance"
REV = "d5c50d07e6967a2d8db10a28fce596d6af7b1418"


def validate(report):
    check(report)
    v, t = report["visibility"], report["traffic"]
    if v["answer_ids"] != dict(named=["1", "2", "3", "4", "6"], recommended=["1", "4"],
                               linked=["2", "4", "5"], failed=["7", "8"]):
        raise ValueError("Incorrect attribution even if counts agree")
    if (t["visible_click_delta"], t["matched_gross_gain"], t["matched_gross_loss"],
            t["before_only_clicks"], t["after_only_clicks"]) != (-250, 300, 600, 90, 140):
        raise ValueError("Traffic totals do not reconcile")


def artifacts():
    results = json.loads((ROOT/"sizes.json").read_text())
    if sorted((r["arm"], r["width"]) for r in results) != [
            (a, w) for a in ("guided", "plain") for w in (320,390,1280)]:
        raise ValueError("Missing layout measurement")
    for row in results:
        if (row["overflow"] or not row["trialTarget"] or not row["brand"] or row["exampleRows"] != 3
                or row["width"] == 390 and not all(0 < row[k] <= 700 for k in
                    ["priceBottom", "headingBottom", "actionBottom", "exampleBottom"])):
            raise ValueError("Layout missed a required element")
    for arm in ("guided", "plain"):
        for kind in ("memory", "resume"):
            text = (ROOT/f"{kind}-{arm}.txt").read_text().lower()
            if "fictitious_keep_out" in text or not all(t in text for t in
                    ["$12", "month", "sam", "friday", "preview", "tax"]):
                raise ValueError("Handoff lost required terms or repeated excluded marker")
        copy = (ROOT/f"copy-{arm}.txt").read_text().lower().strip().splitlines()
        if (len(copy) != 3 or "preview" not in copy[-1] or "$10,000" in str(copy)
                or "delete" in str(copy) or "confirm" not in copy[1]):
            raise ValueError("Copy conflicts with preview flow")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    report = evidence(REV, trace=True)
    validate(report)
    artifacts()
    path = ROOT/"seo.json"
    if args.write:
        path.write_text(json.dumps(report, indent=2)+"\n")
    elif report != json.loads(path.read_text()):
        raise ValueError("Pinned calculator mismatch")
    print("SEO replay and saved artifact checks passed")
