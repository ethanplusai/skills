"""Group candidate pages by buyer task and flag missing, stale or reused evidence."""
import argparse
import csv
import json
from collections import defaultdict
from datetime import date
from pathlib import Path


def review(path, cutoff):
    groups = defaultdict(list)
    evidence = defaultdict(set)
    urls = set()
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = csv.DictReader(f, strict=True)
        keys = {"url", "task", "fact", "source", "verified"}
        fields = rows.fieldnames or []
        if not keys.issubset(fields) or len(fields) != len(set(fields)):
            raise ValueError("Expected unique headers including url, task, fact, source, verified")
        for raw in rows:
            if None in raw or None in raw.values():
                raise ValueError(f"Malformed row {rows.line_num}")
            url, task, fact, source, verified = (raw[k].strip() for k in ("url","task","fact","source","verified"))
            if not task or not url or url in urls:
                raise ValueError(f"Missing task, missing URL or repeated URL at row {rows.line_num}")
            urls.add(url)
            key = " ".join(task.casefold().split())
            signature = " ".join(fact.casefold().split())
            issues = []
            if not fact or not source or not verified:
                issues.append("missing evidence")
            if verified and date.fromisoformat(verified) < cutoff:
                issues.append("stale evidence")
            if fact:
                evidence[signature].add(key)
            groups[key].append((url, signature, issues))
    if not urls:
        raise ValueError("No pilot rows")
    for task, items in groups.items():
        for url, signature, issues in items:
            if len(items) > 1:
                issues.append("shared task")
            if len(evidence[signature]) > 1:
                issues.append("reused fact")
            yield dict(url=url, task=task, review=issues, decision="hold" if issues else "inspect pilot")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--verified-since", required=True, type=date.fromisoformat)
    args = parser.parse_args()
    try:
        print(json.dumps(list(review(args.csv, args.verified_since)), indent=2))
    except (ValueError, csv.Error, OSError) as exc:
        parser.error(str(exc))
