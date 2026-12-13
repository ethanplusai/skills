"""Summarize one brand's manually reviewed JSONL panel without network access."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

GROUP = ("panel", "engine", "mode", "locale", "segment")
FLAGS = ("named", "recommended", "linked")
EVIDENCE = {"named", "recommended", "links"}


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


def score(lines, hosts):
    owned = {hostname(h) for h in hosts}
    groups = {}
    seen = set()
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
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
            if status != "ok":
                if EVIDENCE.intersection(row):
                    raise ValueError("failed attempt has answer fields")
                continue
            if not all(type(row.get(k)) is bool for k in ("named", "recommended")):
                raise ValueError("named and recommended must be booleans")
            if not isinstance(row.get("links"), list):
                raise ValueError("links must be an array")
            cited = {link_host(url) for url in row["links"]}
            counts["named"] += row["named"]
            counts["recommended"] += row["recommended"]
            counts["linked"] += bool(cited & owned)
        except ValueError as exc:
            raise ValueError(f"line {number}: {exc}") from exc
    if not groups:
        raise ValueError("empty panel")
    result = []
    for key, counts in sorted(groups.items()):
        n = counts["ok"]
        failures = {k: counts[k] for k in ("timeout", "error", "unusable")}
        flags = {k: {"count": counts[k], "rate": counts[k] / n if n else None} for k in FLAGS}
        result.append({**dict(zip(GROUP, key)), "attempts": n + sum(failures.values()),
                       "successful": n, "failures": failures, **flags})
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", type=Path)
    parser.add_argument("--host", action="append", required=True)
    args = parser.parse_args()
    try:
        with args.panel.open(encoding="utf-8-sig") as lines:
            print(json.dumps(score(lines, args.host), indent=2))
    except (OSError, ValueError) as error:
        parser.error(str(error))
