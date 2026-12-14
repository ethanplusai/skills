#!/usr/bin/env python3
"""doctor.py -- stdlib-only environment diagnostics for the seo-research skill.

`scripts/seo` is a PEP 723 script: it needs `uv` on PATH just to start, and
`uv` resolves `requests` (and, optionally, `playwright`) into an ephemeral
env before a single line of the CLI runs. That's a bootstrap paradox --
the tool a user reaches for to find out "why won't `seo` run" can't itself
depend on any of the things that might be missing.

So this script imports ONLY the Python standard library. Nothing here may
require `uv`, `requests`, or any other third-party package -- see
tests/test_doctor.py::test_doctor_is_stdlib_only, which parses this file's
AST and asserts every import name is in sys.stdlib_module_names. That test
is the enforcement; keep every import below inside the stdlib or it fails.

Run directly (always works, even with zero deps installed):
    python3 scripts/doctor.py

Or via the CLI, once it's working (same output, relayed):
    seo doctor

Checks, in order:
  - python        Python >= 3.10 (sys.version_info)
  - uv             `uv` on PATH (shutil.which)
  - requests       importable inside the uv-managed script env -- probed
                    by actually running `uv run --script scripts/seo
                    --version` (requires uv; skipped, not failed, if uv
                    itself is missing -- see check_requests)
  - playwright     optional. package + chromium browser, each probed in a
                    subprocess of the SAME python3 interpreter running this
                    script, so "importable by this interpreter" is what's
                    actually being answered, not "importable by whatever
                    `python3` happens to resolve to elsewhere on PATH"
  - home_writable  ~/.seo-research (derived from the live HOME env var) can
                    be created and written to

Output: one human-readable line per check to stdout, followed by exactly
one JSON line: {"checks": [...], "ok": bool}. Exit 0 if every required
(non-optional) check passed, 5 otherwise.
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

REQUIRED_PYTHON = (3, 10)


def check_python() -> dict:
    ok = sys.version_info >= REQUIRED_PYTHON
    detail = (
        f"Python {sys.version_info.major}.{sys.version_info.minor}"
        f".{sys.version_info.micro}"
    )
    return {
        "check": "python",
        "ok": ok,
        "detail": detail,
        "fix": None if ok else (
            f"install Python >= {REQUIRED_PYTHON[0]}.{REQUIRED_PYTHON[1]} "
            "(https://www.python.org/downloads/)"
        ),
    }


def check_uv() -> dict:
    path = shutil.which("uv")
    ok = path is not None
    return {
        "check": "uv",
        "ok": ok,
        "detail": f"found at {path}" if ok else "uv not found on PATH",
        "fix": None if ok else "curl -LsSf https://astral.sh/uv/install.sh | sh",
    }


def check_requests(uv_ok: bool, seo_path: Path) -> dict:
    """Probe `requests` inside the uv-managed script env by actually
    running `scripts/seo --version` through uv -- if uv can resolve and
    launch the script's PEP 723 dependency block, requests is importable
    there. `seo_path` is resolved by the caller relative to doctor.py's own
    location, not cwd, so this works no matter where doctor.py is invoked
    from.

    When uv itself is missing there's nothing to probe with -- reports
    "skipped", not "failed", since that would misattribute the uv problem
    (already reported by check_uv) as a second, separate requests problem.
    """
    if not uv_ok:
        return {
            "check": "requests",
            "ok": None,
            "skipped": True,
            "detail": "skipped: uv not found on PATH, can't probe the script env",
            "fix": None,
        }

    try:
        result = subprocess.run(
            ["uv", "run", "--script", str(seo_path), "--version"],
            capture_output=True, text=True, timeout=60,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return {
            "check": "requests",
            "ok": False,
            "detail": f"failed to launch uv: {exc}",
            "fix": f'"uv run --script {seo_path} --version" failed to launch: "{exc}"',
        }

    ok = result.returncode == 0
    if ok:
        return {
            "check": "requests",
            "ok": True,
            "detail": "requests importable in the uv script env",
            "fix": None,
        }

    output = (result.stdout + result.stderr).strip()
    return {
        "check": "requests",
        "ok": False,
        "detail": f"uv run --script failed (exit {result.returncode})",
        "fix": f'"uv run --script {seo_path} --version" failed: "{output}"',
    }


def _playwright_cache_dir() -> Path:
    """Best-effort platform default for playwright's browser cache, keyed
    off the live HOME/env vars (never a cached Path.home()) so tests can
    redirect it via monkeypatch -- mirrors scripts/seo's _dep_health()."""
    home = Path(os.environ.get("HOME", str(Path.home())))
    if sys.platform == "darwin":
        return home / "Library" / "Caches" / "ms-playwright"
    if sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA")
        return (Path(base) if base else home / "AppData" / "Local") / "ms-playwright"
    base = os.environ.get("XDG_CACHE_HOME")
    return (Path(base) if base else home / ".cache") / "ms-playwright"


def _chromium_installed() -> bool:
    d = _playwright_cache_dir()
    try:
        return d.is_dir() and any(p.name.startswith("chromium") for p in d.iterdir())
    except OSError:
        return False


def check_playwright() -> dict:
    """Optional check. Probes the playwright *package* in a subprocess of
    THIS SAME python3 interpreter (sys.executable) -- not `python3` off
    PATH, which could resolve somewhere else entirely -- then checks the
    chromium browser binary via the ms-playwright cache dir listing.
    Never affects the overall exit code (`optional: true`)."""
    try:
        probe = subprocess.run(
            [sys.executable, "-c",
             "import importlib.util, sys; "
             "sys.exit(0 if importlib.util.find_spec('playwright') else 1)"],
            capture_output=True, text=True, timeout=30,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return {
            "check": "playwright",
            "optional": True,
            "ok": False,
            "status": "probe-failed",
            "detail": f"failed to probe playwright: {exc}",
            "fix": f"the playwright probe subprocess failed: {exc}",
        }

    if probe.returncode != 0:
        return {
            "check": "playwright",
            "optional": True,
            "ok": False,
            "status": "missing",
            "detail": "playwright package not importable (optional -- needed for JS-rendered audits)",
            "fix": 'uv run --with playwright python -c "import playwright"',
        }

    if not _chromium_installed():
        return {
            "check": "playwright",
            "optional": True,
            "ok": False,
            "status": "no-browser",
            "detail": "playwright installed but the chromium browser isn't downloaded",
            "fix": "playwright install chromium",
        }

    return {
        "check": "playwright",
        "optional": True,
        "ok": True,
        "status": "ok",
        "detail": "playwright + chromium ready",
        "fix": None,
    }


def check_home_writable() -> dict:
    override = os.environ.get("SEO_RESEARCH_HOME")
    home_dir = Path(override) if override else Path(os.environ.get("HOME", str(Path.home()))) / ".seo-research"
    try:
        home_dir.mkdir(parents=True, exist_ok=True)
        probe = home_dir / ".doctor-write-probe"
        probe.write_text("ok")
        probe.unlink()
        return {
            "check": "home_writable",
            "ok": True,
            "detail": f"{home_dir} is writable",
            "fix": None,
        }
    except OSError as exc:
        return {
            "check": "home_writable",
            "ok": False,
            "detail": f"{home_dir} is not writable: {exc}",
            "fix": f"make {home_dir.parent} writable, or set SEO_RESEARCH_HOME and UV_CACHE_DIR to writable folders such as $TMPDIR/seo-research and $TMPDIR/uv",
        }


def run_checks() -> list:
    py = check_python()
    uv = check_uv()
    seo_path = Path(__file__).resolve().parent / "seo"
    requests_check = check_requests(uv["ok"], seo_path)
    playwright_check = check_playwright()
    home_check = check_home_writable()
    return [py, uv, requests_check, playwright_check, home_check]


def main() -> int:
    checks = run_checks()

    for c in checks:
        if c.get("skipped"):
            marker = "SKIP"
        elif c["ok"]:
            marker = "OK"
        else:
            marker = "FAIL"
        suffix = " (optional)" if c.get("optional") else ""
        print(f"[{marker}] {c['check']}{suffix}: {c['detail']}")
        if not c["ok"] and not c.get("skipped") and c.get("fix"):
            print(f"       fix: {c['fix']}")

    required_ok = all(
        c["ok"] for c in checks if not c.get("optional") and not c.get("skipped")
    )
    print(json.dumps({"checks": checks, "ok": required_ok}))
    return 0 if required_ok else 5


if __name__ == "__main__":
    sys.exit(main())
