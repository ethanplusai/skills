"""The capability router: preference ladder + walk-down call loop.

`ladder()` turns a Capability into an ordered list of currently-available
Provider instances. `call()` walks that ladder: cache first, budget gate
before any billed call, step down one provider on a transient error,
propagate immediately on anything else, and never retry a billed call
against the same provider.
"""

import os

from core import cache, config, ledger
from core.errors import SeoError
from providers.base import Capability, Provider
from providers.dataforseo import DataForSeoProvider
from providers.free.autocomplete import AutocompleteProvider
from providers.mock import MockProvider

PREFERENCE = {   # per-capability order, lives in code per spec
    Capability.VOLUME:     ["dataforseo", "semrush", "ahrefs", "gsc"],
    Capability.DIFFICULTY: ["dataforseo", "semrush", "ahrefs", "browser"],
    Capability.IDEAS:      ["dataforseo", "semrush", "ahrefs", "gsc",
                            "autocomplete"],
    Capability.SERP:       ["dataforseo", "serper", "browser"],
    Capability.PAGE_PERF:  ["dataforseo", "crux"],
}

# Errors a provider can raise mid-ladder that mean "try the next provider,"
# not "stop." Budget/confirmation errors are deliberately absent from this
# set: those propagate immediately (see call()).
_STEP_DOWN_CODES = {"rate_limited", "quota_exhausted", "captcha", "network", "auth_failed"}


def registry(override: str | None = None) -> dict:
    """Instantiate every currently-usable provider.

    Real adapters (dataforseo, serper, semrush, ahrefs, gsc, crux,
    autocomplete, browser) register themselves here as their owning task
    lands. Registration is unconditional: a provider appears in the
    registry (and therefore in `seo status`'s capability report) whether
    or not credentials are configured; `available()` is the gate that
    keeps an unconfigured provider off the ladder. `mock` is the
    exception: it's included only when SEO_FIXTURES is set or
    `override == "mock"`: see the module docstring in providers/mock.py.
    """
    reg: dict[str, Provider] = {}
    reg["dataforseo"] = DataForSeoProvider()
    reg["autocomplete"] = AutocompleteProvider()
    if os.environ.get("SEO_FIXTURES") or override == "mock":
        reg["mock"] = MockProvider()
    return reg


def ladder(capability: Capability, override: str | None = None) -> list:
    """Available providers for `capability`, in preference order.

    `override` forces a single provider (SeoError "no_provider" if it
    isn't registered/available). Otherwise, mock: when active: always
    leads the ladder: it exists purely to make the eval/CI path
    deterministic, and PREFERENCE (which encodes the *real* providers'
    trade-offs) has no opinion on it.
    """
    reg = registry(override)

    if override is not None:
        provider = reg.get(override)
        if provider is None or not provider.available():
            raise SeoError(
                "no_provider",
                f"provider '{override}' is not available "
                f"(missing credentials, or SEO_FIXTURES unset for mock)",
            )
        if capability not in provider.tiers:
            supported_providers = PREFERENCE.get(capability, [])
            raise SeoError(
                "no_provider",
                f"provider '{override}' does not support {capability.value}; "
                f"configure one of {supported_providers} instead (see `seo setup --provider <name>`)",
            )
        return [provider]

    names = list(PREFERENCE[capability])
    if "mock" in reg and "mock" not in names:
        names.insert(0, "mock")

    return [
        reg[name] for name in names
        if name in reg and capability in reg[name].tiers and reg[name].available()
    ]


def call(capability: Capability, method: str, args: tuple, locale: dict, *,
         fresh: bool = False, confirm_spend: float | None = None,
         override: str | None = None):
    """Walk `ladder(capability, override)`, calling `method(*args, locale)`
    on each provider until one succeeds.

    `override` forces a single provider (e.g. CLI `--provider`): see
    `ladder()`.

    Returns (data, warnings, tiers_used, cache_hits, cost_usd):
      1. cache check first (skipped when fresh=True).
      2. ledger.gate() before any billed call: raises budget_exceeded /
         spend_confirmation_required, which propagate immediately.
      3. invoke; on success: ledger.record() if billed, cache.put(),
         return.
      4. on SeoError in {rate_limited, quota_exhausted, captcha, network,
         auth_failed}: record the failure, append a step-down warning,
         continue to the next provider. Never re-runs a billed call as a
         retry.
      5. anything else (including a provider's own "no_data") propagates
         immediately, with "provider" attached to the error's details -
         it never gets a chance to accumulate alongside other failures.

    Ladder exhaustion (every provider that was tried failed with a
    step-down-eligible SeoError):
      - Exactly one provider was tried: re-raise a SeoError with that
        provider's ORIGINAL code, message, and details (plus "provider"),
        so a single-provider setup (e.g. the mock-only eval/CI path)
        surfaces the real failure: rate_limited with retry_after,
        captcha, etc.: instead of a generic message. So Claude can
        react intelligently (honor Retry-After, distinguish captcha from
        anything else) per the error contract.
      - Two or more providers were tried and all failed: raise a generic
        SeoError("no_data") naming the capability's preferred
        provider/setup, with a "failures" detail listing every
        {"provider", "error", **details} that was collected along the
        way.
      - Zero providers were available (empty ladder): unchanged -
        generic SeoError("no_data") naming the preferred provider/setup.
    """
    cfg = config.load()
    providers = ladder(capability, override)

    warnings: list = []
    tiers_used: list = []
    failures: list = []  # [(provider_name, SeoError), ...]: step-down failures only

    for provider in providers:
        tier = provider.tiers[capability]
        key = cache.cache_key(provider.name, method, {"args": list(args)}, locale)
        tiers_used.append(tier)

        if not fresh:
            cached = cache.get(key)
            if cached is not None:
                return cached, warnings, tiers_used, 1, 0.0

        cost = provider.estimate_cost(capability, args)
        if cost.billed:
            # Raises budget_exceeded / spend_confirmation_required
            # immediately: those are not step-down errors.
            ledger.gate(cost.usd, cfg, confirm_spend)

        try:
            data = getattr(provider, method)(*args, locale)
        except SeoError as e:
            if e.code in _STEP_DOWN_CODES:
                failures.append((provider.name, e))
                warnings.append({
                    "code": e.code,
                    "provider": provider.name,
                    "message": (
                        f"{provider.name} returned {e.code} ({e.message}); "
                        f"stepping down to the next provider"
                    ),
                })
                continue
            # Not step-down-eligible: stop the walk-down here and now
            # (never try the next provider), but attach which provider
            # this came from so the caller can act on it. Built as a dict
            # merge (not **e.details combined with an explicit provider=
            # kwarg) so a SeoError whose own details already happen to
            # contain a "provider" key (e.g. an error fixture) can't
            # collide with it and TypeError -- the router's own provider
            # name always wins.
            details = {**e.details, "provider": provider.name}
            raise SeoError(e.code, e.message, **details) from e

        # A provider may degrade part of its own work instead of raising
        # (e.g. dataforseo's per-term related_keywords failures -- see
        # DataForSeoProvider.last_warnings) and note it on `last_warnings`.
        # There's no other channel for this in the Provider contract
        # (capability methods only return data), so pick it up here on a
        # successful invoke and fold it into our own warnings list.
        provider_warnings = getattr(provider, "last_warnings", []) or []
        warnings.extend(provider_warnings)

        if cost.billed:
            ledger.record(provider.name, method, cost.usd, kind="api")
        # A result an engine failed to finish is not cached: a network error
        # or a rate limit is not the answer, and caching it would serve the
        # same gap until the TTL ran out. The request cap is the one planned
        # limit, so a capped result is kept.
        if not any(w.get("code") != "request_cap" for w in provider_warnings):
            cache.put(key, data, tier)
        return data, warnings, tiers_used, 0, (cost.usd if cost.billed else 0.0)

    best = PREFERENCE[capability][0]
    generic_message = (
        f"no {capability.value} data available from any provider on the "
        f"ladder for this request; configure {best} (see `seo setup "
        f"--provider {best}`), or another provider in "
        f"{PREFERENCE[capability]}, to fill this gap"
    )

    if len(failures) == 1:
        # Exactly one provider was tried and it failed: its original
        # error is the whole story: surface it verbatim (plus which
        # provider it came from) instead of masking it behind a generic
        # no_data.
        name, e = failures[0]
        # Same duplicate-"provider"-key hazard as the immediate-propagate
        # path above -- merge rather than pass provider= alongside
        # **e.details, so the router's own provider name always wins.
        details = {**e.details, "provider": name}
        raise SeoError(e.code, e.message, **details) from e

    if failures:
        # Multiple providers were tried and all failed: no single
        # provider's error tells the whole story, so raise the generic
        # no_data naming the fix, but carry every collected failure so
        # nothing is lost.
        raise SeoError(
            "no_data",
            generic_message,
            failures=[
                {"provider": name, "error": e.code, **e.details}
                for name, e in failures
            ],
        )

    # Zero providers were available (empty ladder) -- unchanged.
    raise SeoError("no_data", generic_message)
