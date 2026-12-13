"""Config file and credential resolution for the seo-research CLI.

Credentials resolve env-first, falling back to `~/.seo-research/config.json`.
`redact()` scrubs every secret currently resolvable from either source out
of arbitrary text, for use on CLI error paths.
"""

import json
import os
import tempfile
from pathlib import Path

from core.errors import SeoError

ENV_CREDS = {
    "dataforseo": ("DATAFORSEO_LOGIN", "DATAFORSEO_PASSWORD"),
    "serper": ("SERPER_API_KEY",),
    "semrush": ("SEMRUSH_API_KEY",),
    "ahrefs": ("AHREFS_API_KEY",),
}

DEFAULTS = {"confirm_threshold_usd": 1.00, "monthly_budget_usd": None}


def config_dir() -> Path:
    """SEO_RESEARCH_HOME if set, else ~/.seo-research, derived from the live
    HOME env var on every call (never a cached Path.home()) so tests can
    redirect it via monkeypatch. The override is for read-only homes."""
    override = os.environ.get("SEO_RESEARCH_HOME")
    if override:
        return Path(override)
    return Path(os.environ["HOME"]) / ".seo-research"


def _config_path() -> Path:
    return config_dir() / "config.json"


def load() -> dict:
    """DEFAULTS overlaid with config.json, if present.

    Raises:
        SeoError: code "invalid_input" if config.json exists but isn't
            valid JSON, or isn't a JSON object.
    """
    cfg = dict(DEFAULTS)
    path = _config_path()
    if not path.exists():
        return cfg

    try:
        stored = json.loads(path.read_text())
    except json.JSONDecodeError as e:
        raise SeoError("invalid_input", f"corrupt config file: {path}", detail=str(e))

    if not isinstance(stored, dict):
        raise SeoError("invalid_input", f"corrupt config file: {path} (expected a JSON object)")

    cfg.update(stored)
    return cfg


def save(cfg: dict) -> None:
    """Write config.json under config_dir(), creating the dir if needed,
    with file mode 0600 (owner read/write only: this file may hold API
    keys).

    Atomic temp-file-then-replace, mirroring ledger._write_entries: write
    to a sibling temp file, chmod it 0600, then os.replace() it over the
    real path. This closes the permission window a plain write_text()
    +chmod() leaves open (the file exists briefly at whatever mode the
    umask gives a fresh file, before the chmod call catches up) and
    avoids ever leaving a corrupt/partial config.json if the write is
    interrupted.
    """
    d = config_dir()
    d.mkdir(parents=True, exist_ok=True)
    path = _config_path()

    with tempfile.NamedTemporaryFile(
        mode="w",
        dir=str(d),
        delete=False,
        suffix=".tmp",
    ) as tmp:
        tmp.write(json.dumps(cfg, indent=2))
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


def credentials(provider: str) -> tuple | None:
    """Resolve credentials for `provider`.

    Env vars are checked first (all vars in ENV_CREDS[provider] must be
    set for the env source to count); otherwise falls back to
    cfg["providers"][provider] from config.json. Returns None if the
    provider is unknown or no credentials are resolvable from either
    source.
    """
    env_names = ENV_CREDS.get(provider)
    if env_names is None:
        return None

    env_values = tuple(os.environ.get(name) for name in env_names)
    if all(v is not None for v in env_values):
        return env_values

    cfg = load()
    stored = cfg.get("providers", {}).get(provider)
    if stored:
        values = stored if isinstance(stored, (list, tuple)) else [stored]
        return tuple(values)

    return None


def redact(text: str) -> str:
    """Replace every secret currently resolvable (from env AND config.json,
    across every provider in ENV_CREDS) with "***" wherever it appears in
    `text`."""
    secrets: set[str] = set()

    for env_names in ENV_CREDS.values():
        for name in env_names:
            value = os.environ.get(name)
            if value:
                secrets.add(value)

    try:
        cfg = load()
    except SeoError:
        # redact() is used on CLI error paths, including the error path
        # for a corrupt config.json itself: never let that raise here.
        cfg = {}
    for stored in cfg.get("providers", {}).values():
        values = stored if isinstance(stored, (list, tuple)) else [stored]
        for value in values:
            if value:
                secrets.add(str(value))

    # Longest secrets first, so no secret is partially masked by a
    # shorter secret that happens to be one of its substrings.
    for secret in sorted(secrets, key=len, reverse=True):
        text = text.replace(secret, "***")
    return text
