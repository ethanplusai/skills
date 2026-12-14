"""Spend ledger, UTC monthly budget, and the pre-call confirmation gate.

The ledger (~/.seo-research/ledger.json) is a flat JSON array of records
appended by `record()`. `gate()` is called by the CLI before any paid
provider call: it enforces the monthly budget (if configured) first, then
the per-call confirmation threshold: budget always wins, even when the
caller already supplied a matching `--confirm-spend`.

Corrupt-file handling is asymmetric on purpose:
  - Reads (`month_spend`, `day_count`) treat a corrupt/unparseable ledger
    as an empty list and never raise. Spend tracking must never block a
    paid call that already passed the gate just because the ledger got
    mangled.
  - `record()` also tolerates a corrupt file: it rewrites the ledger fresh
    (starting a new array) rather than raising, for the same reason: the
    call already happened (or is about to), so we must not lose it or
    crash trying to log it.
"""

import json
import os
import tempfile
from datetime import date, datetime, timezone

from core.config import config_dir
from core.errors import SeoError


def _ledger_path():
    return config_dir() / "ledger.json"


def _read_entries() -> list:
    """Load the ledger as a list of records. Treats a missing, corrupt, or
    non-list ledger file as empty: see module docstring."""
    path = _ledger_path()
    if not path.exists():
        return []

    try:
        data = json.loads(path.read_text())
    except (json.JSONDecodeError, OSError):
        return []

    if not isinstance(data, list):
        return []

    return data


def _write_entries(entries: list) -> None:
    """Atomically write `entries` to the ledger file, creating the config
    dir if needed and setting file mode 0600 (mirrors config.save)."""
    d = config_dir()
    d.mkdir(parents=True, exist_ok=True)
    path = _ledger_path()

    with tempfile.NamedTemporaryFile(
        mode="w",
        dir=str(d),
        delete=False,
        suffix=".tmp",
    ) as tmp:
        tmp.write(json.dumps(entries))
        tmp_path = tmp.name

    try:
        os.chmod(tmp_path, 0o600)
        os.replace(tmp_path, str(path))
    except OSError:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def record(provider: str, endpoint: str, estimated_cost_usd: float,
           kind: str = "api") -> None:
    """Append a spend record to the ledger.

    If the existing ledger file is corrupt, it is rewritten fresh (see
    module docstring) rather than raising: this must never block or
    crash after a paid call has already happened.
    """
    entries = _read_entries()
    entries.append({
        "ts": datetime.now(timezone.utc).isoformat(),
        "provider": provider,
        "endpoint": endpoint,
        "estimated_cost_usd": estimated_cost_usd,
        "kind": kind,
    })
    _write_entries(entries)


def _parse_ts(ts: str) -> datetime:
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def month_spend(now: datetime | None = None) -> float:
    """Sum of estimated_cost_usd for records in the current calendar
    month, UTC. `now` defaults to datetime.now(timezone.utc); pass it
    explicitly in tests to freeze time without monkeypatching datetime."""
    if now is None:
        now = datetime.now(timezone.utc)

    total = 0.0
    for entry in _read_entries():
        try:
            ts = _parse_ts(entry["ts"])
            cost = entry["estimated_cost_usd"]
        except (KeyError, TypeError, ValueError):
            continue
        if ts.year == now.year and ts.month == now.month:
            total += cost
    return total


def day_count(kind: str, local_date: date | None = None) -> int:
    """Count of records of `kind` whose timestamp, converted to local
    time, falls on `local_date` (defaults to today, local)."""
    if local_date is None:
        local_date = datetime.now().astimezone().date()

    count = 0
    for entry in _read_entries():
        try:
            if entry["kind"] != kind:
                continue
            ts = _parse_ts(entry["ts"])
        except (KeyError, TypeError, ValueError):
            continue
        if ts.astimezone().date() == local_date:
            count += 1
    return count


def gate(estimated_cost_usd: float, cfg: dict,
          confirm_spend: float | None) -> None:
    """Raise before a paid call if it would exceed the monthly budget or
    needs (and lacks) spend confirmation.

    Ordering matters: the budget check runs first and always wins, even
    if `confirm_spend` already matches `estimated_cost_usd`: a confirmed
    spend can still blow the monthly budget. Only once the budget check
    passes does the confirmation-threshold check run.
    """
    budget = cfg.get("monthly_budget_usd")
    if budget is not None and month_spend() + estimated_cost_usd > budget:
        raise SeoError(
            "budget_exceeded",
            f"estimated cost {estimated_cost_usd} would exceed monthly "
            f"budget {budget}",
            estimated_cost_usd=estimated_cost_usd,
        )

    threshold = cfg["confirm_threshold_usd"]
    if estimated_cost_usd > threshold:
        matches = (
            confirm_spend is not None
            and round(confirm_spend, 4) == round(estimated_cost_usd, 4)
        )
        if not matches:
            raise SeoError(
                "spend_confirmation_required",
                f"estimated cost {estimated_cost_usd} exceeds confirmation "
                f"threshold {threshold}; pass --confirm-spend "
                f"{estimated_cost_usd}",
                estimated_cost_usd=estimated_cost_usd,
            )
