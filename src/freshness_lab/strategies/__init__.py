from .base import Strategy
from .fixed_ttl import FixedTTLStrategy
from .no_cache import NoCacheStrategy

STRATEGY_REGISTRY: dict[str, type[Strategy]] = {
    "no_cache": NoCacheStrategy,
    "fixed_ttl": FixedTTLStrategy,
}

__all__ = ["Strategy", "NoCacheStrategy", "FixedTTLStrategy", "STRATEGY_REGISTRY"]
