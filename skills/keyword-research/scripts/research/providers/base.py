"""Provider ABC, Capability enum, and CallCost: the contract every SEO
data provider (paid API, free official API, or best-effort observation)
implements. The router (`core.router`) walks providers per capability in
preference order; this module defines what a provider IS, not how the
walk-down happens.
"""

import abc
import enum
from dataclasses import dataclass


class Capability(str, enum.Enum):
    """One (source, capability) axis of the tier ladder. Values are the
    strings used in cache keys, ledger records, and CLI --provider help."""

    VOLUME = "volume"
    DIFFICULTY = "difficulty"
    IDEAS = "ideas"
    SERP = "serp"
    PAGE_PERF = "page_performance"


@dataclass
class CallCost:
    """What a provider expects a given call to cost, before making it."""

    usd: float
    billed: bool


class Provider(abc.ABC):
    """Base class for every data provider.

    Subclasses declare which capabilities they support via `tiers` (a
    {Capability: tier} map) and implement only the capability methods
    that map covers: the defaults here raise NotImplementedError so a
    provider that only does SERP, say, never has to stub out `keywords`.
    """

    name: str
    label: str          # "first-class" | "community-tested" | "free"
    PRICING_AS_OF: str  # e.g. "2026-07-17": surfaces in runtime messages
    tiers: dict          # {Capability: int}

    @abc.abstractmethod
    def available(self) -> bool:
        """True if this provider has usable credentials (or, for
        credential-free providers, is simply ready to serve)."""

    @abc.abstractmethod
    def estimate_cost(self, capability: "Capability", request) -> CallCost:
        """Best-effort pre-call cost estimate for `request` (the same
        positional-args tuple the caller will pass to the capability
        method)."""

    @abc.abstractmethod
    def validate_credentials(self) -> dict:
        """whoami/balance-style check, for `seo setup --check`."""

    # Capability methods. Every value returned must be schema-normalized
    # (Task 1 shapes): adapters own the raw -> normalized mapping.
    # Subclasses implement only the methods their `tiers` map declares;
    # the rest fall through to NotImplementedError.

    def keywords(self, terms: list, locale: dict) -> list:
        raise NotImplementedError(f"{self.name} does not implement keywords()")

    def serp(self, term: str, locale: dict) -> dict:
        raise NotImplementedError(f"{self.name} does not implement serp()")

    def ideas(self, seed: str, locale: dict) -> list:
        raise NotImplementedError(f"{self.name} does not implement ideas()")
