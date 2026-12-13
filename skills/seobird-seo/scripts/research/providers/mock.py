"""MockProvider: the eval and CI backbone. Serves recorded fixture
responses through the real routing and normalization path, so evals and
CI runs are deterministic and keyless.

Active only when the caller opts in: SEO_FIXTURES env var set, or an
explicit `--provider mock` override: see `core.router.registry()`.
"""

import json
import os
import re
from pathlib import Path

from core.errors import SeoError
from providers.base import Capability, CallCost, Provider

_DEFAULT_FIXTURE_DIR = (
    Path(__file__).resolve().parent.parent.parent / "tests" / "fixtures" / "mock"
)

# estimate_cost() only receives `capability`, not the method name, so this
# is how it recovers which fixture family (and therefore which method) a
# given capability maps to. Volume and difficulty share the `keywords`
# endpoint, same as every real keyword-data provider (one call returns
# both, plus cpc).
_METHOD_BY_CAPABILITY = {
    Capability.VOLUME: "keywords",
    Capability.DIFFICULTY: "keywords",
    Capability.IDEAS: "ideas",
    Capability.SERP: "serp",
    Capability.PAGE_PERF: "page_performance",
}

_DEFAULT_COST = CallCost(usd=0.01, billed=True)


def _slugify(term: str) -> str:
    """Lowercase, collapse whitespace to hyphens. Deliberately minimal:
    it must turn "med spa software" into "med-spa-software" while leaving
    an already-slug-shaped term like "rate_limited" untouched, so the
    checked-in error fixtures (`error__rate_limited.json`) are reachable
    by using that literal string as a query term."""
    return re.sub(r"\s+", "-", str(term).strip().lower())


class MockProvider(Provider):
    name = "mock"
    label = "first-class"
    PRICING_AS_OF = "2026-07-17"
    tiers = {c: 1 for c in Capability}

    def __init__(self, fixture_dir=None):
        """`fixture_dir` overrides fixture resolution for this instance
        only: handy for tests that need two differently-primed mock
        providers side by side. Production resolution order is the
        SEO_FIXTURES env var, then the bundled tests/fixtures/mock."""
        self._fixture_dir_override = Path(fixture_dir) if fixture_dir else None

    def _fixture_dir(self) -> Path:
        if self._fixture_dir_override is not None:
            return self._fixture_dir_override
        env = os.environ.get("SEO_FIXTURES")
        if env:
            return Path(env)
        return _DEFAULT_FIXTURE_DIR

    def available(self) -> bool:
        return True

    def validate_credentials(self) -> dict:
        return {
            "ok": True,
            "provider": self.name,
            "detail": "fixtures only, no credentials required",
        }

    @staticmethod
    def _primary_term(request) -> str:
        first = request[0]
        if isinstance(first, (list, tuple)):
            return str(first[0])
        return str(first)

    def _load_fixture(self, method: str, primary_term: str) -> dict:
        """Look up the fixture for this (method, term).

        Checks the specific `{method}__{slug}.json` file first; if it
        doesn't exist, falls back to `error__{slug}.json`: a term-only
        namespace evals use to inject a given error (rate_limited,
        captcha, ...) deterministically, by querying that term, regardless
        of which capability/method is under test.
        """
        slug = _slugify(primary_term)
        d = self._fixture_dir()
        specific = d / f"{method}__{slug}.json"
        generic = d / f"error__{slug}.json"
        path = specific if specific.exists() else generic

        if not path.exists():
            raise SeoError(
                "no_data",
                f"mock: no fixture for {method} '{primary_term}' "
                f"(expected {specific} or {generic})",
            )
        try:
            return json.loads(path.read_text())
        except json.JSONDecodeError as e:
            raise SeoError("no_data", f"mock: corrupt fixture {path}", detail=str(e))

    def estimate_cost(self, capability: Capability, request) -> CallCost:
        method = _METHOD_BY_CAPABILITY.get(capability)
        if method is None:
            return _DEFAULT_COST
        try:
            fixture = self._load_fixture(method, self._primary_term(request))
        except SeoError:
            # No canned fixture yet for this term: still report the
            # default cost so budget-gate evals work without one existing.
            return _DEFAULT_COST
        usd = fixture.get("estimated_cost_usd", _DEFAULT_COST.usd)
        return CallCost(usd=usd, billed=True)

    def _fetch(self, method: str, primary_term: str):
        fixture = self._load_fixture(method, primary_term)
        if "error" in fixture:
            code = fixture["error"]
            message = fixture.get("message", f"mock provider: injected {code}")
            rest = {k: v for k, v in fixture.items() if k not in ("error", "message")}
            raise SeoError(code, message, **rest)
        return fixture["data"]

    def keywords(self, terms: list, locale: dict) -> list:
        term = terms[0] if terms else ""
        return self._fetch("keywords", term)

    def serp(self, term: str, locale: dict) -> dict:
        return self._fetch("serp", term)

    def ideas(self, seed: str, locale: dict) -> list:
        return self._fetch("ideas", seed)
