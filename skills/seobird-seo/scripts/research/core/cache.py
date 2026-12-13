"""Locale-keyed response cache with per-tier TTLs.

Entries live under `config_dir()/cache/<key>.json`. `cache_key()` folds
locale into the key (spec rule: the same params under a different locale
must never collide). `get()` stamps `from_cache: True` onto every metric
object in the stored payload while preserving the original `retrieved_at`,
so callers can tell a cache hit from a fresh fetch without losing when the
data was actually retrieved.
"""

import hashlib
import json
import os
import tempfile
import time

from core.config import config_dir

TTL_BY_TIER = {1: 30 * 86400, 2: 7 * 86400, 3: 1 * 86400, 4: 0}


def _cache_dir():
    return config_dir() / "cache"


def cache_key(provider: str, endpoint: str, params: dict, locale: dict) -> str:
    """sha256 hex of the canonicalized (provider, endpoint, params, locale).

    Locale is ALWAYS part of the key (spec): identical params under a
    different locale must produce a different key.
    """
    blob = json.dumps(
        {"p": provider, "e": endpoint, "params": params, "locale": locale},
        sort_keys=True,
    )
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def _stamp_from_cache(node):
    """Recursively walk dicts/lists, stamping from_cache=True onto every
    metric object (a dict carrying both "source" and "tier"), preserving
    any existing retrieved_at."""
    if isinstance(node, dict):
        if "source" in node and "tier" in node:
            node["from_cache"] = True
        for value in node.values():
            _stamp_from_cache(value)
    elif isinstance(node, list):
        for item in node:
            _stamp_from_cache(item)


def get(key: str) -> dict | None:
    """Return the stored payload for `key`, with from_cache=True stamped
    onto every metric object it contains. Returns None if there's no
    entry, or if the entry is older than its stored TTL.

    Treats corrupt or truncated cache files (invalid JSON, missing keys,
    read errors) as cache misses: returns None and optionally deletes
    the bad file."""
    path = _cache_dir() / f"{key}.json"
    if not path.exists():
        return None

    try:
        entry = json.loads(path.read_text())
        if time.time() - entry["stored_at"] > entry["ttl"]:
            return None
        payload = entry["payload"]
    except (json.JSONDecodeError, KeyError, TypeError, OSError):
        # Corrupt cache file: delete it and return None (treat as miss).
        try:
            path.unlink()
        except OSError:
            pass
        return None

    _stamp_from_cache(payload)
    return payload


def put(key: str, payload: dict, tier: int) -> None:
    """Write `payload` under config_dir()/cache/<key>.json, wrapped with
    stored_at/ttl metadata. Tier 4 has TTL 0: never write anything for it,
    since a zero-TTL entry could never be read back as valid.

    Writes atomically: writes to a temp file in the cache directory, then
    replaces the final path."""
    ttl = TTL_BY_TIER[tier]
    if ttl == 0:
        return

    d = _cache_dir()
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"{key}.json"
    entry = {"stored_at": time.time(), "ttl": ttl, "payload": payload}

    # Write to temp file in the same directory, then atomically replace.
    with tempfile.NamedTemporaryFile(
        mode="w",
        dir=str(d),
        delete=False,
        suffix=".tmp",
    ) as tmp:
        tmp.write(json.dumps(entry))
        tmp_path = tmp.name

    try:
        os.replace(tmp_path, str(path))
    except OSError:
        # Clean up temp file if replace fails.
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def stats() -> dict:
    """{"entries": n, "path": str} for `seo status`."""
    d = _cache_dir()
    if not d.exists():
        return {"entries": 0, "path": str(d)}
    entries = sum(1 for p in d.iterdir() if p.suffix == ".json")
    return {"entries": entries, "path": str(d)}
