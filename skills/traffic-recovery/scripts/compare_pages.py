"""Compare two English Search Console Pages CSV exports without treating absent rows as zero."""

import argparse
import csv
import json
import math
from pathlib import Path


def read_pages(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        headers = reader.fieldnames or []
        key = next((name for name in ("Top pages", "Page") if name in headers), None)
        if not key or not {"Clicks", "Impressions"}.issubset(headers):
            raise ValueError(f"{path.name}: expected Top pages (or Page), Clicks and Impressions")
        if len(set(headers)) != len(headers):
            raise ValueError(f"{path.name}: duplicate column names")
        rows = {}
        for row in reader:
            url = (row[key] or "").strip()
            if not url or url in rows or None in row:
                raise ValueError(f"{path.name}, row {reader.line_num}: missing or duplicate URL, or extra fields")
            counts = []
            for field in ("Clicks", "Impressions"):
                value = (row[field] or "").strip()
                if not value.isascii() or not value.isdecimal():
                    raise ValueError(f"{path.name}, row {reader.line_num}: expected a nonnegative integer for {field}")
                counts.append(int(value))
            position = None
            if "Position" in headers:
                raw = (row["Position"] or "").strip()
                try:
                    position = float(raw) if raw else None
                    if position is not None and (not math.isfinite(position) or position < 1):
                        position = None
                except ValueError:
                    position = None  # a localized decimal; read it from the export by hand
            rows[url] = (*counts, position)
        return rows


def compare(before, after, limit):
    changes = []
    for url in before.keys() & after.keys():
        old_clicks, old_impressions, old_position = before[url]
        new_clicks, new_impressions, new_position = after[url]
        prior_ctr = old_clicks / old_impressions if old_impressions else None
        current_ctr = new_clicks / new_impressions if new_impressions else None
        # The exposure and response terms from references/traffic.md. They sum to
        # the click change and use the prior CTR as the baseline; they describe
        # the change, they do not explain it. Undefined if a window had no impressions.
        both = prior_ctr is not None and current_ctr is not None
        changes.append({
            "page": url,
            "clicks_before": old_clicks,
            "clicks_after": new_clicks,
            "click_delta": new_clicks - old_clicks,
            "impressions_before": old_impressions,
            "impressions_after": new_impressions,
            "ctr_before": prior_ctr,
            "ctr_after": current_ctr,
            "exposure_term": round((new_impressions - old_impressions) * prior_ctr, 1) if both else None,
            "response_term": round(new_impressions * (current_ctr - prior_ctr), 1) if both else None,
            "position_before": old_position,
            "position_after": new_position,
        })
    changes.sort(key=lambda row: (row["click_delta"], row["page"]))
    before_only = sorted(before.keys() - after.keys())
    after_only = sorted(after.keys() - before.keys())
    total_loss = -sum(row["click_delta"] for row in changes if row["click_delta"] < 0)
    for row in changes:
        if row["click_delta"] < 0 and total_loss:
            row["share_of_matched_loss"] = round(-row["click_delta"] / total_loss, 3)
    prior_clicks = sum(v[0] for v in before.values())
    current_clicks = sum(v[0] for v in after.values())
    return {
        "visible_click_delta": current_clicks - prior_clicks,
        "matched_gross_loss": total_loss,
        "matched_gross_gain": sum(max(0, row["click_delta"]) for row in changes),
        "before_only_clicks": sum(before[url][0] for url in before_only),
        "after_only_clicks": sum(after[url][0] for url in after_only),
        "visible_totals": {
            "clicks_before": prior_clicks,
            "clicks_after": current_clicks,
            "impressions_before": sum(v[1] for v in before.values()),
            "impressions_after": sum(v[1] for v in after.values()),
        },
        "matched_pages": len(changes),
        "matched_click_delta": sum(row["click_delta"] for row in changes),
        "before_only_count": len(before_only),
        "before_only_sample": before_only[:limit],
        "after_only_count": len(after_only),
        "after_only_sample": after_only[:limit],
        "losses": [row for row in changes if row["click_delta"] < 0][:limit],
        "gains": [row for row in reversed(changes) if row["click_delta"] > 0][:limit],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--limit", type=int, default=10, help="maximum rows per list")
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be positive")
    try:
        result = compare(read_pages(args.before), read_pages(args.after), args.limit)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
