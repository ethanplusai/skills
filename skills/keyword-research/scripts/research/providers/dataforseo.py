"""DataForSeoProvider -- the first-class, dogfooded adapter.

Basic auth (login/password from `config.credentials("dataforseo")`) against
`https://api.dataforseo.com/v3`. Every billed endpoint is a POST that wraps
its payload in a single-task array (`[payload]`) and returns a response
shaped `{"tasks": [{"status_code": ..., "result": [...]}]}` -- note that
task-level `status_code` is a DataForSEO-specific code (20000 == ok, >=40000
== error), distinct from the HTTP status code on the response itself. Both
layers are checked: `_raise_for_http` for the HTTP layer, `_check_task_status`
for the task layer.

Retry policy (spec-mandated): billed POSTs are never retried -- a failure
propagates immediately (or steps down to the next provider, at the router
level) rather than spending money twice on a maybe-transient error. Only the
free, idempotent `GET /appendix/user_data` call (used for `validate_credentials`)
gets a bounded retry: 2 retries, exponential backoff, honoring a `Retry-After`
response header when present.
"""

import time
from datetime import date

import requests

from core import schema
from core.config import credentials
from core.errors import SeoError
from providers.base import Capability, CallCost, Provider

BASE_URL = "https://api.dataforseo.com/v3"
SOURCE = "dataforseo"
PRICING_AS_OF = "2026-07-17"

# Snapshot per-call rates from DataForSEO's published docs/pricing pages as
# of PRICING_AS_OF. These are adapter metadata for estimate_cost() -- not
# billing truth (DataForSEO's own response `cost` field, when present, is
# authoritative for what actually got charged; re-record this table from a
# live smoke run if pricing has drifted).
COST_TABLE = {
    "search_volume": 0.075,
    "bulk_keyword_difficulty": 0.0103,
    "related_keywords": 0.0103,
    "keyword_ideas": 0.0103,
    "serp_organic_live_advanced": 0.003,
}

_REQUEST_TIMEOUT = 30
_UNBILLED_RETRIES = 2
_BACKOFF_BASE_SECONDS = 0.5
_RETRYABLE_STATUS = {429, 500, 502, 503, 504}

# keywords() batches search_volume + bulk_keyword_difficulty (both billed,
# both already-succeeded by the time we get here) then calls
# _related_keywords() once per term. A per-term failure in that loop must
# not discard the already-billed volume/difficulty data by raising -- it
# degrades (related -> [], a note on last_warnings) for codes where the
# failure is plausibly transient or term-specific. auth_failed is
# deliberately excluded: every subsequent call would fail too, so raising
# immediately (rather than burning through the rest of the batch) is
# correct there.
_DEGRADE_CODES = {"rate_limited", "quota_exhausted", "network", "no_data"}


def _today() -> str:
    return date.today().isoformat()


def _locale_payload(locale: dict) -> dict:
    payload = {}
    location = (locale or {}).get("location")
    if location:
        payload["location_name"] = location
    language = (locale or {}).get("language")
    if language:
        payload["language_code"] = language
    return payload


def _parse_retry_after(resp) -> int | None:
    value = resp.headers.get("Retry-After")
    if value is None:
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _backoff_delay(attempt: int) -> float:
    return _BACKOFF_BASE_SECONDS * (2 ** attempt)


def _raise_for_http(resp, endpoint_label: str) -> None:
    status = resp.status_code
    if status == 401:
        raise SeoError("auth_failed", f"dataforseo: authentication failed calling {endpoint_label}")
    if status == 429:
        raise SeoError(
            "rate_limited",
            f"dataforseo: rate limited calling {endpoint_label}",
            retry_after=_parse_retry_after(resp),
        )
    if status == 402:
        raise SeoError("quota_exhausted", f"dataforseo: insufficient funds calling {endpoint_label}")
    if status >= 500:
        raise SeoError("network", f"dataforseo: server error ({status}) calling {endpoint_label}")
    if status >= 400:
        raise SeoError("no_data", f"dataforseo: HTTP {status} calling {endpoint_label}")


def _check_task_status(task: dict, endpoint_label: str) -> None:
    code = task.get("status_code")
    if code is None or code < 40000:
        return
    message = task.get("status_message") or f"dataforseo task error {code}"
    lowered = message.lower()
    if 40200 <= code < 40300 or "insufficient" in lowered or "payment" in lowered:
        raise SeoError("quota_exhausted", f"dataforseo {endpoint_label}: {message}")
    if code in (40100, 40101, 40102) or "auth" in lowered or "credentials" in lowered:
        raise SeoError("auth_failed", f"dataforseo {endpoint_label}: {message}")
    raise SeoError("no_data", f"dataforseo {endpoint_label}: task error {code}: {message}")


def _first_task_result(payload: dict, endpoint_label: str) -> list:
    try:
        tasks = payload.get("tasks") or []
    except AttributeError:
        raise SeoError("no_data", f"dataforseo {endpoint_label}: malformed response body")
    if not tasks:
        raise SeoError("no_data", f"dataforseo {endpoint_label}: no tasks in response")
    task = tasks[0]
    _check_task_status(task, endpoint_label)
    return task.get("result") or []


def _data_period_from_monthly_searches(monthly: list) -> str | None:
    if not monthly:
        return None
    ordered = sorted(monthly, key=lambda m: (m.get("year", 0), m.get("month", 0)))
    start, end = ordered[0], ordered[-1]
    return f"{start['year']:04d}-{start['month']:02d}..{end['year']:04d}-{end['month']:02d}"


def _volume_metric(search_volume, monthly_searches, retrieved_at):
    return schema.metric(
        search_volume,
        source=SOURCE,
        tier=1,
        retrieved_at=retrieved_at,
        data_period=_data_period_from_monthly_searches(monthly_searches or []),
        period="avg_monthly_12mo",
    )


def _difficulty_metric(value):
    return schema.metric(value, source=SOURCE, tier=1, scale="0-100",
                          provider_metric="dataforseo_difficulty")


def _cpc_metric(value):
    return schema.metric(value, source=SOURCE, tier=1, currency="USD")


class DataForSeoProvider(Provider):
    name = "dataforseo"
    label = "first-class"
    PRICING_AS_OF = PRICING_AS_OF
    tiers = {
        Capability.VOLUME: 1,
        Capability.DIFFICULTY: 1,
        Capability.IDEAS: 1,
        Capability.SERP: 1,
    }

    def __init__(self):
        # Populated by capability methods that degrade part of their own
        # work instead of raising (see _DEGRADE_CODES above); reset at the
        # start of each capability method. router.call() reads this via
        # getattr(provider, "last_warnings", []) after a successful invoke
        # and merges it into the warnings list it returns -- there's no
        # other channel from adapter to router for this since the Provider
        # contract's capability methods only return data.
        self.last_warnings: list[dict] = []

    # -- credentials ---------------------------------------------------

    def available(self) -> bool:
        return credentials("dataforseo") is not None

    def _require_creds(self) -> tuple:
        creds = credentials("dataforseo")
        if creds is None:
            raise SeoError(
                "auth_failed",
                "dataforseo credentials not configured; run "
                "`seo setup --provider dataforseo --login ... --password ...`",
            )
        return tuple(creds)

    def validate_credentials(self) -> dict:
        result = self._get_with_retry("/appendix/user_data", endpoint_label="appendix/user_data")
        info = result[0] if result else {}
        money = info.get("money") or {}
        login = info.get("login")
        return {
            "ok": True,
            "provider": self.name,
            "login": login,
            "balance_usd": money.get("balance"),
            "detail": f"authenticated as {login}" if login else "authenticated",
        }

    # -- HTTP plumbing ---------------------------------------------------

    def _post(self, path: str, payload: dict, *, endpoint_label: str) -> list:
        """Billed call. Never retried -- a failure here propagates (or the
        router steps down to the next provider); we do not spend money
        twice chasing a maybe-transient error."""
        login, password = self._require_creds()
        try:
            resp = requests.post(
                f"{BASE_URL}{path}", auth=(login, password), json=[payload],
                timeout=_REQUEST_TIMEOUT,
            )
        except requests.exceptions.RequestException as exc:
            raise SeoError("network", f"dataforseo: network error calling {endpoint_label}: {exc}")
        _raise_for_http(resp, endpoint_label)
        return _first_task_result(resp.json(), endpoint_label)

    def _get_with_retry(self, path: str, *, endpoint_label: str) -> list:
        """Free, idempotent call. Bounded retry (2, exponential backoff,
        honoring Retry-After) on transient failures; auth failures are not
        retried."""
        login, password = self._require_creds()
        attempt = 0
        resp = None
        while True:
            try:
                resp = requests.get(
                    f"{BASE_URL}{path}", auth=(login, password), timeout=_REQUEST_TIMEOUT,
                )
            except requests.exceptions.RequestException as exc:
                if attempt < _UNBILLED_RETRIES:
                    time.sleep(_backoff_delay(attempt))
                    attempt += 1
                    continue
                raise SeoError("network", f"dataforseo: network error calling {endpoint_label}: {exc}")

            if resp.status_code in _RETRYABLE_STATUS and attempt < _UNBILLED_RETRIES:
                delay = _parse_retry_after(resp)
                if delay is None:
                    delay = _backoff_delay(attempt)
                time.sleep(delay)
                attempt += 1
                continue
            break

        _raise_for_http(resp, endpoint_label)
        return _first_task_result(resp.json(), endpoint_label)

    # -- estimate_cost ---------------------------------------------------

    def estimate_cost(self, capability: Capability, request) -> CallCost:
        if capability in (Capability.VOLUME, Capability.DIFFICULTY):
            terms = request[0] if request else []
            n_terms = len(terms) if isinstance(terms, (list, tuple)) else 1
            n_terms = max(n_terms, 1)
            usd = (
                COST_TABLE["search_volume"]
                + COST_TABLE["bulk_keyword_difficulty"]
                + COST_TABLE["related_keywords"] * n_terms
            )
            return CallCost(usd=round(usd, 4), billed=True)
        if capability is Capability.IDEAS:
            return CallCost(usd=COST_TABLE["keyword_ideas"], billed=True)
        if capability is Capability.SERP:
            return CallCost(usd=COST_TABLE["serp_organic_live_advanced"], billed=True)
        return CallCost(usd=0.0, billed=False)

    # -- keywords ---------------------------------------------------------

    def keywords(self, terms: list, locale: dict) -> list:
        self._require_creds()
        self.last_warnings = []
        terms = list(terms)
        locale_payload = _locale_payload(locale)
        retrieved_at = _today()

        volume_result = self._post(
            "/keywords_data/google_ads/search_volume/live",
            {"keywords": terms, **locale_payload},
            endpoint_label="keywords_data/google_ads/search_volume/live",
        )
        # DataForSEO lowercases keywords in its responses regardless of the
        # casing they were requested with -- casefold both sides of every
        # join against these dicts so a mixed-case request term (e.g.
        # "Med Spa Software") still finds its already-billed row instead
        # of falling through to unavailable(). The user's original casing
        # is preserved in the output record via `term` below, never the
        # dict key.
        volume_by_kw = {
            row["keyword"].casefold(): row for row in volume_result if row.get("keyword")
        }

        difficulty_result = self._post(
            "/dataforseo_labs/google/bulk_keyword_difficulty/live",
            {"keywords": terms, **locale_payload},
            endpoint_label="dataforseo_labs/google/bulk_keyword_difficulty/live",
        )
        difficulty_by_kw = {}
        for res in difficulty_result:
            for item in res.get("items") or []:
                if item.get("keyword"):
                    difficulty_by_kw[item["keyword"].casefold()] = item

        rows = []
        for term in terms:
            term_key = term.casefold()
            vol_row = volume_by_kw.get(term_key)
            if vol_row is not None and vol_row.get("search_volume") is not None:
                volume = _volume_metric(vol_row["search_volume"], vol_row.get("monthly_searches"),
                                         retrieved_at)
            else:
                volume = schema.unavailable("dataforseo returned no search_volume for this term")

            diff_val = difficulty_by_kw.get(term_key, {}).get("keyword_difficulty")
            if diff_val is not None:
                difficulty = _difficulty_metric(diff_val)
            else:
                difficulty = schema.unavailable("dataforseo returned no keyword_difficulty for this term")

            cpc_val = vol_row.get("cpc") if vol_row else None
            if cpc_val is not None:
                cpc = _cpc_metric(cpc_val)
            else:
                cpc = schema.unavailable("dataforseo returned no cpc for this term")

            try:
                related = self._related_keywords(term, locale_payload, retrieved_at)
            except SeoError as e:
                if e.code not in _DEGRADE_CODES:
                    # auth_failed (and anything else not in the degrade
                    # set): every subsequent call would fail too, so this
                    # still propagates rather than looping through the
                    # rest of the batch.
                    raise
                related = []
                self.last_warnings.append({
                    "code": e.code,
                    "term": term,
                    "message": (
                        f"dataforseo: related_keywords degraded for "
                        f"'{term}' ({e.code}): {e.message}"
                    ),
                })

            rows.append({
                "keyword": term,
                "volume": volume,
                "difficulty": difficulty,
                "cpc": cpc,
                "related": related,
            })
        return rows

    def _related_keywords(self, term: str, locale_payload: dict, retrieved_at: str) -> list:
        result = self._post(
            "/dataforseo_labs/google/related_keywords/live",
            {"keyword": term, "limit": 10, **locale_payload},
            endpoint_label="dataforseo_labs/google/related_keywords/live",
        )
        rows = []
        for res in result:
            for item in res.get("items") or []:
                kd = item.get("keyword_data") or {}
                keyword = kd.get("keyword")
                if not keyword:
                    continue
                info = kd.get("keyword_info") or {}
                props = kd.get("keyword_properties") or {}

                if info.get("search_volume") is not None:
                    volume = _volume_metric(info["search_volume"], info.get("monthly_searches"),
                                             retrieved_at)
                else:
                    volume = schema.unavailable("no search_volume in related_keywords response")

                difficulty_val = props.get("keyword_difficulty")
                if difficulty_val is not None:
                    difficulty = _difficulty_metric(difficulty_val)
                else:
                    difficulty = schema.unavailable("no keyword_difficulty in related_keywords response")

                cpc_val = info.get("cpc")
                if cpc_val is not None:
                    cpc = _cpc_metric(cpc_val)
                else:
                    cpc = schema.unavailable("no cpc in related_keywords response")

                rows.append({
                    "keyword": keyword,
                    "volume": volume,
                    "difficulty": difficulty,
                    "cpc": cpc,
                })
        return rows

    # -- serp ---------------------------------------------------------

    def serp(self, term: str, locale: dict) -> dict:
        self._require_creds()
        self.last_warnings = []
        locale_payload = _locale_payload(locale)
        payload = {"keyword": term, "device": (locale or {}).get("device", "desktop"), **locale_payload}

        result = self._post(
            "/serp/google/organic/live/advanced", payload,
            endpoint_label="serp/google/organic/live/advanced",
        )
        retrieved_at = _today()

        results = []
        features = []
        paa = []
        for res in result:
            for item in res.get("items") or []:
                item_type = item.get("type")
                if item_type in ("organic", "featured_snippet"):
                    results.append({
                        "position": item.get("rank_absolute") or item.get("rank_group"),
                        "url": item.get("url"),
                        "domain": item.get("domain"),
                        "title": item.get("title"),
                        "type": item_type,
                        "source": SOURCE,
                        "tier": 1,
                    })
                elif item_type == "people_also_ask":
                    for paa_item in item.get("items") or []:
                        question = paa_item.get("question")
                        if question:
                            paa.append({"question": question, "source": SOURCE, "tier": 1})
                elif item_type is not None:
                    features.append({"type": item_type, "source": SOURCE, "tier": 1})

        return {
            "query": term,
            "results": results,
            "features": features,
            "paa": paa,
            "retrieved_at": retrieved_at,
        }

    # -- ideas ---------------------------------------------------------

    def ideas(self, seed: str, locale: dict) -> list:
        self._require_creds()
        self.last_warnings = []
        locale_payload = _locale_payload(locale)
        payload = {"keywords": [seed], "limit": 50, **locale_payload}

        result = self._post(
            "/dataforseo_labs/google/keyword_ideas/live", payload,
            endpoint_label="dataforseo_labs/google/keyword_ideas/live",
        )
        retrieved_at = _today()

        rows = []
        for res in result:
            for item in res.get("items") or []:
                keyword = item.get("keyword")
                if not keyword:
                    continue
                info = item.get("keyword_info") or {}
                row = {
                    "idea": keyword,
                    "seed": seed,
                    "modifier": None,
                    "engines": ["dataforseo"],
                    "source": SOURCE,
                    "tier": 1,
                    "retrieved_at": retrieved_at,
                }
                if info.get("search_volume") is not None:
                    row["volume"] = _volume_metric(info["search_volume"], info.get("monthly_searches"),
                                                     retrieved_at)
                rows.append(row)
        return rows
