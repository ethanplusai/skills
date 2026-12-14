"""AutocompleteProvider -- the free, keyless Tier 3 `ideas` adapter.

Hits three unofficial (undocumented, drift-prone) autocomplete/suggest
endpoints -- Google, YouTube, and Bing -- and returns whatever raw
suggestion strings they hand back. These are Tier 3 *observed strings*,
not demand data: no volume, no ranking, no claim that a string is a good
topic. Any demand inference belongs to the report layer, never here (see
`--enrich`, wired in scripts/seo, which attaches real Tier 1 volume via
the ordinary VOLUME capability/spend-gate path -- there is no separate
enrichment rule).

Expansion strategy (spec-mandated): the seed itself, `seed + " " + a..z`
suffixes, and question-prefix modifiers (`who/what/how/vs/for/near` +
seed) -- each queried against all three engines. That's naturally far
more combinations than any one invocation should fire at these unofficial
hosts, so `MAX_REQUESTS_PER_INVOCATION` caps the total and a randomized
`time.sleep` runs between requests as a politeness measure. A case-
insensitive dedup collapses the same suggestion string observed from
multiple modifiers/engines into one row, unioning which engines produced
it. A failing engine (bad status, network error, unparseable body)
degrades that engine's contribution to the invocation -- fewer ideas plus
one `last_warnings` entry per engine -- rather than raising; a single
free suggest host being down must never fail the whole `ideas` call.

`request_args()` is exported (not just internal) so
`scripts/smoke_free_endpoints.py` -- a manual-only script that hits each
endpoint once by hand to check whether they're still shaped the way this
adapter expects -- builds requests from the same single source of truth
rather than a copy that could quietly drift.
"""

import random
import string
import time
from datetime import date

import requests

from providers.base import Capability, CallCost, Provider

SOURCE = "autocomplete"
PRICING_AS_OF = "2026-07-17"  # free forever; kept for status-report symmetry with billed adapters

MAX_REQUESTS_PER_INVOCATION = 40
_SLEEP_MIN = 0.3
_SLEEP_MAX = 0.9
_REQUEST_TIMEOUT = 10

_ENGINES = ("google", "youtube", "bing")

# Module-level so tests can monkeypatch either to exercise cap enforcement
# independent of the shipped default modifier count.
_SUFFIXES = tuple(string.ascii_lowercase)
_QUESTION_PREFIXES = ("who", "what", "how", "vs", "for", "near")

_GOOGLE_SUGGEST_URL = "https://suggestqueries.google.com/complete/search"
# osjson.aspx answers 204 with no body since late 2026; qsonhs.aspx still serves suggestions.
_BING_SUGGEST_URL = "https://api.bing.com/qsonhs.aspx"


class _SuggestError(Exception):
    """Internal only -- one engine's request failed. Caught inside
    `ideas()` and folded into `last_warnings`; never raised out of it."""

    def __init__(self, code: str, message: str):
        self.code = code
        self.message = message
        super().__init__(message)


def _today() -> str:
    return date.today().isoformat()


def _modifiers() -> list:
    """Ordered modifier list: the seed itself (None), then the `a..z`
    suffixes, then the question prefixes -- reads `_SUFFIXES` and
    `_QUESTION_PREFIXES` fresh every call so monkeypatching either module
    constant (as the cap-enforcement test does) takes effect."""
    return [None, *_SUFFIXES, *_QUESTION_PREFIXES]


def _query_for(seed: str, modifier: str | None) -> str:
    if modifier is None:
        return seed
    if modifier in _QUESTION_PREFIXES:
        return f"{modifier} {seed}"
    return f"{seed} {modifier}"


def request_args(engine: str, query: str, lang: str) -> tuple[str, dict]:
    """(url, params) for `engine`'s suggest endpoint. Shared by
    `ideas()` and `scripts/smoke_free_endpoints.py` so the endpoint
    shapes live in exactly one place."""
    if engine == "google":
        return _GOOGLE_SUGGEST_URL, {"client": "firefox", "hl": lang, "q": query}
    if engine == "youtube":
        return _GOOGLE_SUGGEST_URL, {"client": "firefox", "hl": lang, "q": query, "ds": "yt"}
    if engine == "bing":
        return _BING_SUGGEST_URL, {"type": "cb", "q": query, "cc": lang}
    raise ValueError(f"unknown engine: {engine!r}")


def _fetch_suggestions(engine: str, query: str, lang: str) -> list:
    url, params = request_args(engine, query, lang)
    try:
        resp = requests.get(url, params=params, timeout=_REQUEST_TIMEOUT)
    except requests.exceptions.RequestException as exc:
        raise _SuggestError("network", f"{engine}: network error: {exc}")

    if resp.status_code == 429:
        raise _SuggestError("rate_limited", f"{engine}: HTTP 429")
    if resp.status_code != 200:
        raise _SuggestError("no_data", f"{engine}: HTTP {resp.status_code}")

    try:
        body = resp.json()
        if engine == "bing":
            suggestions = [
                item["Txt"]
                for group in body["AS"].get("Results", [])
                for item in group.get("Suggests", [])
            ]
        else:
            suggestions = body[1]
    except (ValueError, TypeError, IndexError, KeyError, AttributeError) as exc:
        raise _SuggestError("no_data", f"{engine}: malformed response body: {exc}")

    if not isinstance(suggestions, list):
        raise _SuggestError("no_data", f"{engine}: malformed response body (suggestions not a list)")
    return suggestions


class AutocompleteProvider(Provider):
    name = "autocomplete"
    label = "free"
    PRICING_AS_OF = PRICING_AS_OF
    tiers = {Capability.IDEAS: 3}

    def __init__(self):
        # Reset at the start of ideas() -- see the Provider ABC docstring
        # and router.call()'s merge-on-success behavior.
        self.last_warnings: list[dict] = []

    def available(self) -> bool:
        # Keyless, free -- always ready to serve.
        return True

    def validate_credentials(self) -> dict:
        return {
            "ok": True,
            "provider": self.name,
            "detail": "no credentials required (free, unofficial suggest endpoints)",
        }

    def estimate_cost(self, capability: Capability, request) -> CallCost:
        return CallCost(usd=0.0, billed=False)

    def ideas(self, seed: str, locale: dict) -> list:
        self.last_warnings = []
        lang = (locale or {}).get("language") or "en"
        retrieved_at = _today()

        jobs = [
            (modifier, engine, _query_for(seed, modifier))
            for modifier in _modifiers()
            for engine in _ENGINES
        ]
        sent = 0
        unsent: list = []

        failed_engines: set = set()
        # normalized (lowercased, stripped) idea text -> row-in-progress.
        collected: dict[str, dict] = {}

        for i, (modifier, engine, query) in enumerate(jobs):
            if engine in failed_engines:
                # Already know this engine is down (from an earlier job
                # in this same invocation) -- firing more requests at it
                # is pure waste (and, for a rate-limited engine, actively
                # counterproductive). Skip without touching the sleep
                # pacing below, since no request fired here.
                continue
            if sent >= MAX_REQUESTS_PER_INVOCATION:
                # The cap counts requests actually sent, so a failed engine's
                # slots go to the engines still answering. What it cuts off is
                # reported below, never dropped silently.
                unsent.append(modifier)
                continue
            sent += 1

            try:
                suggestions = _fetch_suggestions(engine, query, lang)
            except _SuggestError as e:
                if engine not in failed_engines:
                    failed_engines.add(engine)
                    self.last_warnings.append({
                        "code": e.code,
                        "engine": engine,
                        "message": (
                            f"autocomplete: {engine} suggest degraded ({e.code}): "
                            f"{e.message}; continuing with remaining engines"
                        ),
                    })
                suggestions = []

            for raw in suggestions:
                text = str(raw).strip()
                if not text:
                    continue
                key = text.lower()
                entry = collected.get(key)
                if entry is None:
                    collected[key] = {"idea": text, "modifier": modifier, "engines": {engine}}
                else:
                    entry["engines"].add(engine)

            # Sleep between consecutive ACTUAL requests, never after the
            # last one -- with failed engines now skipped outright (see
            # above), "the last one" isn't simply `i == len(jobs) - 1`
            # anymore: a still-healthy engine's job earlier in the list
            # can be the true last actual request if every job after it
            # belongs to an engine that's failed by this point (including
            # this one, if it just failed). Look ahead against the
            # now-current `failed_engines` to find out.
            has_more_actual_requests = sent < MAX_REQUESTS_PER_INVOCATION and any(
                later_engine not in failed_engines for _, later_engine, _ in jobs[i + 1:]
            )
            if has_more_actual_requests:
                time.sleep(random.uniform(_SLEEP_MIN, _SLEEP_MAX))

        if unsent:
            skipped = list(dict.fromkeys("(seed)" if m is None else m for m in unsent))
            self.last_warnings.append({
                "code": "request_cap",
                "engine": None,
                "message": (
                    f"autocomplete: stopped at {MAX_REQUESTS_PER_INVOCATION} requests; "
                    f"not queried: {', '.join(skipped)}. Run again with a narrower seed "
                    "for those modifiers."
                ),
            })

        return [
            {
                "idea": entry["idea"],
                "seed": seed,
                "modifier": entry["modifier"],
                "engines": sorted(entry["engines"]),
                "source": SOURCE,
                "tier": 3,
                "retrieved_at": retrieved_at,
            }
            for entry in collected.values()
        ]
