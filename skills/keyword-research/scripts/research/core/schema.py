"""Normalized response schema shared by all five seo-research commands.

Every adapter, the CLI, the tier-ladder rules, and the eval suite build
against the shapes defined here. Nothing downstream should hand-roll a
response dict: build it with `envelope()`, `metric()`, and `unavailable()`,
and check it with `validate()`.
"""

SCHEMA_VERSION = "1"
COMMANDS = ("keywords", "ideas", "serp", "audit", "status")

_VALID_TIERS = (1, 2, 3, 4)


def default_locale() -> dict:
    """The default locale used when the caller doesn't specify one."""
    return {"location": "United States", "language": "en", "device": "desktop"}


def metric(value, *, source: str, tier: int, retrieved_at: str | None = None,
           data_period: str | None = None, from_cache: bool = False,
           **extra) -> dict:
    """Build a metric object.

    `extra` carries per-metric fields such as `period`, `scale`,
    `provider_metric`, `currency`. `tier` must be one of (1, 2, 3, 4).

    Tier 4 is expressed as labels/signals, never numbers: Tier 4 metrics
    may not carry a numeric `value` and raise ValueError if given one.
    """
    if tier not in _VALID_TIERS:
        raise ValueError(f"tier must be one of {_VALID_TIERS}, got {tier!r}")
    if tier == 4 and isinstance(value, (int, float)) and not isinstance(value, bool):
        raise ValueError(
            "tier 4 metrics may not carry a numeric value; "
            "express Tier 4 as a label/signal, not a number"
        )

    m = {"value": value, "source": source, "tier": tier, "from_cache": from_cache}
    if retrieved_at is not None:
        m["retrieved_at"] = retrieved_at
    if data_period is not None:
        m["data_period"] = data_period
    m.update(extra)
    return m


def unavailable(reason: str) -> dict:
    """A metric field that no tier could fill."""
    return {"value": None, "unavailable_reason": reason}


def envelope(command: str, locale: dict, data: list, *,
             warnings: list | None = None,
             tiers_used: list[int] | None = None,
             cache_hits: int = 0,
             estimated_cost_usd: float = 0.0) -> dict:
    """The full response envelope, exactly as specced."""
    return {
        "schema_version": SCHEMA_VERSION,
        "command": command,
        "locale": locale,
        "data": data,
        "warnings": warnings if warnings is not None else [],
        "provenance": {
            "tiers_used": tiers_used if tiers_used is not None else [],
            "cache_hits": cache_hits,
            "estimated_cost_usd": estimated_cost_usd,
        },
    }


# ---------------------------------------------------------------------------
# validate()
# ---------------------------------------------------------------------------

def _check_metric_field(val, path: str, violations: list[str]) -> None:
    """Validate a single metric-or-unavailable field."""
    if not isinstance(val, dict):
        violations.append(f"{path}: expected a metric or unavailable object, got {type(val).__name__}")
        return
    if "value" not in val:
        violations.append(f"{path}: metric object missing 'value'")
        return

    value = val["value"]
    if value is None:
        if not val.get("unavailable_reason"):
            violations.append(f"{path}: null value missing unavailable_reason")
        return

    if "source" not in val:
        violations.append(f"{path}: metric missing source")
    if "tier" not in val:
        violations.append(f"{path}: metric missing tier")
    else:
        tier = val["tier"]
        if tier not in _VALID_TIERS:
            violations.append(f"{path}: tier {tier!r} not in {_VALID_TIERS}")
        elif tier == 4 and isinstance(value, (int, float)) and not isinstance(value, bool):
            violations.append(f"{path}: tier 4 metric must not carry a numeric value")


def _check_metric_map(val, path: str, violations: list[str]) -> None:
    """Validate a metric-map field (e.g. audit performance.crux/psi), which
    is either an `unavailable()` object or a dict of sub-metric name -> metric."""
    if not isinstance(val, dict):
        violations.append(f"{path}: expected a metric-map or unavailable object, got {type(val).__name__}")
        return
    if "value" in val:
        _check_metric_field(val, path, violations)
        return
    for name, sub in val.items():
        _check_metric_field(sub, f"{path}.{name}", violations)


def _require_keys(row, keys, path, violations) -> None:
    if not isinstance(row, dict):
        violations.append(f"{path}: expected an object, got {type(row).__name__}")
        return
    for key in keys:
        if key not in row:
            violations.append(f"{path}: missing '{key}'")


def _validate_keyword_row(row, path: str, violations: list[str], *, nested: bool = False) -> None:
    required = ("keyword", "volume", "difficulty", "cpc") if nested else \
        ("keyword", "volume", "difficulty", "cpc", "related")
    _require_keys(row, required, path, violations)
    if not isinstance(row, dict):
        return

    for field in ("volume", "difficulty", "cpc"):
        if field in row:
            _check_metric_field(row[field], f"{path}.{field}", violations)

    if not nested and "related" in row:
        related = row["related"]
        if not isinstance(related, list):
            violations.append(f"{path}.related: expected a list")
        else:
            for i, r in enumerate(related):
                _validate_keyword_row(r, f"{path}.related[{i}]", violations, nested=True)


def _validate_idea_row(row, path: str, violations: list[str]) -> None:
    _require_keys(row, ("idea", "seed", "modifier", "engines", "source", "tier", "retrieved_at"),
                  path, violations)
    if not isinstance(row, dict):
        return

    if "engines" in row and not isinstance(row["engines"], list):
        violations.append(f"{path}.engines: expected a list")
    if "tier" in row and row["tier"] not in _VALID_TIERS:
        violations.append(f"{path}.tier: {row['tier']!r} not in {_VALID_TIERS}")
    if "volume" in row:
        _check_metric_field(row["volume"], f"{path}.volume", violations)


def _validate_serp_record(rec, path: str, violations: list[str]) -> None:
    _require_keys(rec, ("query", "results", "features", "paa", "retrieved_at"), path, violations)
    if not isinstance(rec, dict):
        return

    results = rec.get("results")
    if "results" in rec:
        if not isinstance(results, list):
            violations.append(f"{path}.results: expected a list")
        else:
            for i, r in enumerate(results):
                item_path = f"{path}.results[{i}]"
                _require_keys(r, ("position", "url", "domain", "title", "type", "source", "tier"),
                              item_path, violations)
                if isinstance(r, dict) and "tier" in r and r["tier"] not in _VALID_TIERS:
                    violations.append(f"{item_path}.tier: {r['tier']!r} not in {_VALID_TIERS}")

    for list_field, item_keys in (("features", ("type", "source", "tier")),
                                   ("paa", ("question", "source", "tier"))):
        if list_field in rec:
            items = rec[list_field]
            if not isinstance(items, list):
                violations.append(f"{path}.{list_field}: expected a list")
            else:
                for i, item in enumerate(items):
                    item_path = f"{path}.{list_field}[{i}]"
                    _require_keys(item, item_keys, item_path, violations)
                    if isinstance(item, dict) and "tier" in item and item["tier"] not in _VALID_TIERS:
                        violations.append(f"{item_path}.tier: {item['tier']!r} not in {_VALID_TIERS}")


def _validate_audit_row(row, path: str, violations: list[str]) -> None:
    _require_keys(row, ("url", "checks", "performance"), path, violations)
    if not isinstance(row, dict):
        return

    if "checks" in row:
        checks = row["checks"]
        if not isinstance(checks, list):
            violations.append(f"{path}.checks: expected a list")
        else:
            for i, c in enumerate(checks):
                item_path = f"{path}.checks[{i}]"
                _require_keys(c, ("check_id", "status", "detail", "source", "tier"), item_path, violations)
                if isinstance(c, dict):
                    if "status" in c and c["status"] not in ("pass", "fail", "warn", "unavailable"):
                        violations.append(f"{item_path}.status: {c['status']!r} not a valid status")
                    if "tier" in c and c["tier"] not in _VALID_TIERS:
                        violations.append(f"{item_path}.tier: {c['tier']!r} not in {_VALID_TIERS}")

    if "performance" in row:
        perf = row["performance"]
        if not isinstance(perf, dict):
            violations.append(f"{path}.performance: expected an object")
        else:
            for field in ("crux", "psi"):
                if field not in perf:
                    violations.append(f"{path}.performance: missing '{field}'")
                else:
                    _check_metric_map(perf[field], f"{path}.performance.{field}", violations)


def _validate_status_record(rec, path: str, violations: list[str]) -> None:
    _require_keys(rec, ("version", "providers", "budget", "cache", "dep_health"), path, violations)
    if not isinstance(rec, dict):
        return

    if "providers" in rec:
        providers = rec["providers"]
        if not isinstance(providers, list):
            violations.append(f"{path}.providers: expected a list")
        else:
            for i, p in enumerate(providers):
                item_path = f"{path}.providers[{i}]"
                _require_keys(p, ("name", "label", "configured", "capabilities", "detail"), item_path, violations)
                if isinstance(p, dict) and "capabilities" in p:
                    caps = p["capabilities"]
                    if not isinstance(caps, list):
                        violations.append(f"{item_path}.capabilities: expected a list")
                    else:
                        for j, c in enumerate(caps):
                            cap_path = f"{item_path}.capabilities[{j}]"
                            _require_keys(c, ("capability", "tier"), cap_path, violations)
                            if isinstance(c, dict) and "tier" in c and c["tier"] not in _VALID_TIERS:
                                violations.append(f"{cap_path}.tier: {c['tier']!r} not in {_VALID_TIERS}")

    if "budget" in rec:
        _require_keys(rec["budget"], ("monthly_limit_usd", "spent_month_usd", "remaining_usd",
                                       "confirm_threshold_usd"), f"{path}.budget", violations)
    if "cache" in rec:
        _require_keys(rec["cache"], ("entries", "path"), f"{path}.cache", violations)
    if "dep_health" in rec:
        _require_keys(rec["dep_health"], ("uv", "requests", "playwright"), f"{path}.dep_health", violations)


_ROW_VALIDATORS = {
    "keywords": _validate_keyword_row,
    "ideas": _validate_idea_row,
    "serp": _validate_serp_record,
    "audit": _validate_audit_row,
    "status": _validate_status_record,
}


def validate(payload: dict) -> list[str]:
    """Return a list of violations (empty == valid).

    Checks: schema_version, command in COMMANDS, locale keys, per-command
    record shape, every metric has source+tier, tier-4-not-numeric,
    null-needs-reason.
    """
    violations: list[str] = []
    if not isinstance(payload, dict):
        return [f"payload: expected an object, got {type(payload).__name__}"]

    if payload.get("schema_version") != SCHEMA_VERSION:
        violations.append(
            f"schema_version: expected {SCHEMA_VERSION!r}, got {payload.get('schema_version')!r}")

    command = payload.get("command")
    if command not in COMMANDS:
        violations.append(f"command: {command!r} not in {COMMANDS}")

    locale = payload.get("locale")
    if not isinstance(locale, dict):
        violations.append("locale: expected an object")
    else:
        for key in ("location", "language", "device"):
            if key not in locale:
                violations.append(f"locale: missing '{key}'")

    data = payload.get("data")
    if not isinstance(data, list):
        violations.append("data: expected a list")
    elif command in _ROW_VALIDATORS:
        validator = _ROW_VALIDATORS[command]
        for i, row in enumerate(data):
            validator(row, f"data[{i}]", violations)

    provenance = payload.get("provenance")
    if not isinstance(provenance, dict):
        violations.append("provenance: expected an object")
    else:
        for key in ("tiers_used", "cache_hits", "estimated_cost_usd"):
            if key not in provenance:
                violations.append(f"provenance: missing '{key}'")

    if not isinstance(payload.get("warnings"), list):
        violations.append("warnings: expected a list")

    return violations


# ---------------------------------------------------------------------------
# schema_for()
# ---------------------------------------------------------------------------

_METRIC_DOC = "metric{value, source, tier, retrieved_at?, data_period?, from_cache, ...} | unavailable{value: null, unavailable_reason}"

_RECORD_SCHEMAS = {
    "keywords": {
        "keyword": "str",
        "volume": _METRIC_DOC,
        "difficulty": "metric{value, scale, provider_metric} | unavailable",
        "cpc": "metric{value, currency} | unavailable",
        "related": "list[keyword-row]: full-metric Tier 1 rows, same shape, no nested 'related'",
    },
    "ideas": {
        "idea": "str",
        "seed": "str",
        "modifier": "str | null",
        "engines": "list[str]",
        "source": "str",
        "tier": "int: suggestion strings are Tier 3 observations",
        "retrieved_at": "str",
        "volume": f"{_METRIC_DOC}: present only after --enrich",
    },
    "serp": {
        "query": "str",
        "results": "list[{position: int, url: str, domain: str, title: str, type: str, source: str, tier: int}]",
        "features": "list[{type: str, source: str, tier: int}]",
        "paa": "list[{question: str, source: str, tier: int}]",
        "retrieved_at": "str",
    },
    "audit": {
        "url": "str",
        "checks": "list[{check_id: str, status: pass|fail|warn|unavailable, detail: str, source: str, tier: int}]",
        "performance": {
            "crux": "metric-map{metric_name: metric} | unavailable",
            "psi": "metric-map{metric_name: metric} | unavailable",
        },
    },
    "status": {
        "version": "str",
        "providers": "list[{name: str, label: str, configured: bool, "
                     "capabilities: list[{capability: str, tier: int}], detail: str}]",
        "budget": "{monthly_limit_usd: float | null, spent_month_usd: float, "
                  "remaining_usd: float | null, confirm_threshold_usd: float}",
        "cache": "{entries: int, path: str}",
        "dep_health": "{uv: bool, requests: bool, playwright: str}",
    },
}

_ENVELOPE_DOC = {
    "schema_version": f"str, currently {SCHEMA_VERSION!r}",
    "command": f"str, one of {COMMANDS}",
    "locale": "{location: str, language: str, device: str}",
    "data": "list: shape depends on command, see `seo schema <command>`",
    "warnings": "list[str]",
    "provenance": {
        "tiers_used": "list[int]: tiers actually queried, in ladder order",
        "cache_hits": "int: count of records served from cache",
        "estimated_cost_usd": "float: best-effort spend estimate for this call",
    },
}


def schema_for(command: str | None = None) -> dict:
    """The JSON-serializable schema doc for one command, or the envelope
    doc when `command` is None. This is what `seo schema` prints."""
    if command is None:
        return {"schema_version": SCHEMA_VERSION, "envelope": _ENVELOPE_DOC}
    if command not in COMMANDS:
        raise ValueError(f"unknown command: {command!r}, expected one of {COMMANDS}")
    return {
        "schema_version": SCHEMA_VERSION,
        "command": command,
        "record": _RECORD_SCHEMAS[command],
    }
