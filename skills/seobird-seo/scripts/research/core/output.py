"""Output rendering for the CLI: pretty JSON to stdout, CSV flattening,
and file writes that refuse to clobber an existing report.
"""

import csv
import io
import json
from pathlib import Path

from core import config
from core.errors import SeoError


def _flatten_cell(value):
    """Render one CSV cell.

    Metric objects (`{"value": ..., "source": ..., "tier": ..., ...}`)
    render as `"value (tier N, source)"`. `unavailable()` objects
    (`{"value": None, "unavailable_reason": ...}`) render as `"n/a"`.
    Any other nested dict/list is JSON-encoded so the row still round-trips.
    """
    if isinstance(value, dict) and "value" in value:
        v = value["value"]
        if v is None:
            return "n/a"
        tier = value.get("tier")
        source = value.get("source")
        if tier is not None and source is not None:
            return f"{v} (tier {tier}, {source})"
        return v
    if isinstance(value, (dict, list)):
        return json.dumps(value)
    return value


def _to_csv(rows: list) -> str:
    """Flatten a list of record dicts into CSV text, columns taken from
    the first row's keys."""
    if not rows:
        return ""
    fieldnames = list(rows[0].keys())
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: _flatten_cell(row.get(k)) for k in fieldnames})
    return buf.getvalue()


def emit(envelope: dict, *, as_csv: bool = False, out: str | None = None) -> None:
    """Render `envelope`.

    Default: pretty JSON to stdout. `as_csv=True` flattens `envelope["data"]`
    rows into CSV (metric objects render as "value (tier N, source)" cells).
    `out`, if given, writes the rendered text to that path instead of
    stdout, refusing to overwrite an existing file.
    """
    if as_csv:
        text = _to_csv(envelope.get("data", []))
    else:
        text = json.dumps(envelope, indent=2)

    # Every stdout print and --out file write goes through redact() -- a
    # leaked secret embedded in envelope data/warnings must never reach
    # either destination unmasked, same discipline as every other stdout
    # path in the CLI (see scripts/seo's _print_json).
    text = config.redact(text)

    if out is not None:
        path = Path(out)
        if path.exists():
            raise SeoError("invalid_input", f"refusing to overwrite: {out}")
        path.write_text(text)
        return

    print(text)


def report_filename(command: str, slug: str, date: str, ext: str) -> str:
    """The standard report filename: `seo-<command>-<slug>-<date>.<ext>`."""
    return f"seo-{command}-{slug}-{date}.{ext}"
