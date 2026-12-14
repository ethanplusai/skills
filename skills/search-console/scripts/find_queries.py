"""Shortlist visible English GSC Queries rows for manual page inspection."""

import argparse
import csv
import json
import math
import re
from pathlib import Path

COMPARISON = re.compile(
    r"(?i)\b(vs|versus|compar(e|ed|ing|isons?)|alternatives?|competitors?|"
    r"instead of|replacements?|better than|difference between|switch(ing)? from)\b"
)


def shortlist(path, limit):
    rows = []
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        fields = reader.fieldnames or []
        key = next((k for k in ("Top queries", "Query") if k in fields), None)
        if (not key or len(set(fields)) != len(fields)
                or not {"Clicks", "Impressions", "Position"}.issubset(fields)
                or {"Page", "Top pages"}.intersection(fields)):
            raise ValueError("expected a Queries export with Clicks, Impressions and Position")
        for row in reader:
            query = (row[key] or "").strip()
            counts = [(row[k] or "").strip() for k in ("Clicks", "Impressions")]
            if not query or query in seen or None in row or not all(
                    s.isascii() and s.isdecimal() for s in counts):
                raise ValueError(f"row {reader.line_num}: check query, duplicates and counts")
            seen.add(query)
            clicks, impressions = map(int, counts)
            raw = (row["Position"] or "").strip()
            position = float(raw) if raw else None
            if position is not None and (not math.isfinite(position) or position < 1):
                raise ValueError(f"row {reader.line_num}: invalid position")
            words = " ".join(query.split())
            tags = []
            if len(words.split()) >= 8:
                tags.append("long")
            if COMPARISON.search(words):
                tags.append("comparison")
            if position is not None and 4 <= position <= 20:
                tags.append("refresh")
            if tags and impressions:
                rows.append(dict(query=query, clicks=clicks, impressions=impressions,
                                 ctr=clicks / impressions, position=position, tags=tags))
    rows.sort(key=lambda r: (-r["impressions"], r["ctr"], r["query"]))
    return {"visible": len(seen), "candidates": len(rows), "rows": rows[:limit]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("queries", type=Path)
    parser.add_argument("--limit", type=int, default=20)
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be positive")
    try:
        print(json.dumps(shortlist(args.queries, args.limit), ensure_ascii=False, indent=2))
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
