"""Summarize one brand's manually reviewed JSONL panel without network access."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

GROUP = ("panel", "engine", "mode", "locale", "segment")
FLAGS = ("named", "recommended", "linked")
MANUAL = {"named", "recommended"}
TEXT = {"answer", "picks"}
EVIDENCE = MANUAL | TEXT | {"links"}


def hostname(value):
    if not isinstance(value, str):
        raise ValueError("expected a host name")
    host = value.removesuffix(".").encode("idna").decode("ascii").lower()
    if len(host) > 253 or any(not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
                              for label in host.split(".")):
        raise ValueError("expected a hostname without scheme, port or path")
    return host


def link_host(url):
    if not isinstance(url, str) or re.search(r"[\s\\\x00-\x1f]", url):
        raise ValueError("invalid link")
    parts = urlsplit(url)
    if (parts.scheme not in ("http", "https") or not parts.hostname
            or parts.username is not None or parts.port == 0):
        raise ValueError("expected an HTTP(S) link without credentials")
    return hostname(parts.hostname)


def normalize(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("expected nonempty text")
    return " ".join(value.casefold().split())


def signals(row, aliases):
    if not aliases:
        if TEXT.intersection(row) or not all(type(row.get(k)) is bool for k in MANUAL):
            raise ValueError("use reviewed booleans or select --brand for answer and picks")
        return row["named"], row["recommended"]
    if MANUAL.intersection(row) or not isinstance(row.get("picks"), list):
        raise ValueError("expected answer and picks without manual flags")
    prose = normalize(row.get("answer"))
    picks = {normalize(item) for item in row["picks"]}

    def present(name):
        return re.search(r"(?<!\w)" + re.escape(name) + r"(?!\w)", prose) is not None

    if not all(present(name) for name in picks):
        raise ValueError("picks must be literal names from the answer")
    return any(present(name) for name in aliases), bool(aliases & picks)


def unique_fields(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate JSON field")
    return dict(pairs)


def score(lines, hosts, brands=(), *, include_ids=False, review=None):
    aliases = {normalize(name) for name in brands}
    owned = {hostname(h) for h in hosts}
    groups = {}
    evidence = {}
    seen = set()
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line, object_pairs_hook=unique_fields)
            if not isinstance(row, dict) or any(not isinstance(row.get(k), str) or not row[k].strip()
                                                 for k in (*GROUP, "id", "status")):
                raise ValueError("missing id, group or status")
            key = tuple(row[k].strip() for k in GROUP)
            if key[-1] not in ("branded", "discovery"):
                raise ValueError("invalid segment")
            uid = row["id"].strip()
            if uid in seen:
                raise ValueError("duplicate id")
            seen.add(uid)
            counts = groups.setdefault(key, Counter())
            status = row["status"]
            if status not in ("ok", "timeout", "error", "unusable"):
                raise ValueError("invalid status")
            counts[status] += 1
            if include_ids:
                ids = evidence.setdefault(key, {k: [] for k in (*FLAGS, "failed")})
                if status != "ok":
                    ids["failed"].append(uid)
            if status != "ok":
                if EVIDENCE.intersection(row):
                    raise ValueError("failed attempt has answer fields")
                if review is not None:
                    review[uid] = (key, status, None, (), None)
                continue
            named, recommended = signals(row, aliases)
            if not isinstance(row.get("links"), list):
                raise ValueError("links must be an array")
            cited = {link_host(url) for url in row["links"]}
            if review is not None:
                review[uid] = (key, status, row.get("answer"), tuple(sorted(row["links"])),
                               (named, recommended))
            for flag, present in zip(FLAGS, (named, recommended, bool(cited & owned))):
                counts[flag] += present
                if include_ids and present:
                    ids[flag].append(uid)
        except ValueError as exc:
            raise ValueError(f"line {number}: {exc}") from exc
    if not groups:
        raise ValueError("empty panel")
    result = []
    for key, counts in sorted(groups.items()):
        n = counts["ok"]
        failures = {k: counts[k] for k in ("timeout", "error", "unusable")}
        flags = {k: {"count": counts[k], "rate": counts[k] / n if n else None} for k in FLAGS}
        result.append({**({"answer_ids": evidence[key]} if include_ids else {}),
                       **dict(zip(GROUP, key)), "attempts": n + sum(failures.values()),
                       "successful": n, "failures": failures, **flags})
    return result


def reviewed_score(primary, secondary, hosts, brands, include_ids):
    first, second = {}, {}
    result = score(primary, hosts, brands, include_ids=include_ids, review=first)
    score(secondary, hosts, brands, review=second)
    if first.keys() != second.keys():
        raise ValueError("review ID mismatch: " + json.dumps(sorted(first.keys() ^ second.keys())))
    conflicts = []
    for uid, row in first.items():
        other = second[uid]
        if row[:-1] != other[:-1]:
            raise ValueError("review evidence mismatch for " + json.dumps(uid))
        if row[-1] != other[-1]:
            conflicts.append(uid)
    if conflicts:
        raise ValueError("review required for answer IDs " + json.dumps(sorted(conflicts)))
    return result


def prepare_review(lines, hosts, brands):
    """Separate explicit names from advice without publishing provisional rates."""
    if not brands:
        raise ValueError("review preparation requires --brand")
    aliases = {normalize(name) for name in brands}
    queue = {"review": [], "absent": [], "failed": []}

    def validated_rows():
        for number, line in enumerate(lines, 1):
            if not line.strip():
                continue
            row = json.loads(line, object_pairs_hook=unique_fields)
            if not isinstance(row, dict) or "picks" in row or MANUAL.intersection(row):
                raise ValueError(f"line {number}: expected unreviewed answer data")
            if row.get("status") == "ok":
                row["picks"] = []
            yield json.dumps(row)
            # The shared scorer has now validated this row, including ID and links.
            uid = row["id"].strip()
            if row["status"] != "ok":
                queue["failed"].append(uid)
            elif signals(row, aliases)[0]:
                queue["review"].append(dict(id=uid, target=brands, answer=row["answer"]))
            else:
                queue["absent"].append(uid)

    score(validated_rows(), hosts, brands)
    return queue


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", type=Path)
    parser.add_argument("--host", action="append", required=True)
    parser.add_argument("--brand", action="append", default=[],
                        help="derive signals from answer and picks, repeat for aliases of one brand")
    parser.add_argument("--include-ids", action="store_true",
                        help="include matching and failed answer IDs for local reconciliation")
    parser.add_argument("--review-against", type=Path,
                        help="withhold rates if a second review disagrees for this target")
    parser.add_argument("--prepare-review", action="store_true",
                        help="queue explicit brand matches for review without links or rates")
    args = parser.parse_args()
    try:
        with args.panel.open(encoding="utf-8-sig") as lines:
            if args.prepare_review:
                if args.review_against or args.include_ids:
                    raise ValueError("prepare reviews separately from scoring")
                result = prepare_review(lines, args.host, args.brand)
            elif args.review_against:
                if args.panel.samefile(args.review_against):
                    raise ValueError("use a separate review file")
                with args.review_against.open(encoding="utf-8-sig") as other:
                    result = reviewed_score(lines, other, args.host, args.brand, args.include_ids)
            else:
                result = score(lines, args.host, args.brand, include_ids=args.include_ids)
            print(json.dumps(result, indent=2))
    except (OSError, ValueError) as error:
        parser.error(str(error))
