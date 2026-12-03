"""Fixed-TTL strategy: cache each record for a constant lifetime.

Simple baseline: on request, if a cached snapshot exists and its age is less
than `ttl_s`, serve it; otherwise fetch live and store the fresh snapshot.
"""

from __future__ import annotations

from ..cache import CacheBackend, InMemoryCache
from ..models import Request
from .base import FetchFn, HandleResult, Strategy
from .no_cache import LIVE_FETCH_LATENCY_MS

CACHE_HIT_LATENCY_MS = 8.0


class FixedTTLStrategy(Strategy):
    name = "fixed_ttl"

    def __init__(
        self,
        ttl_s: float,
        cache: CacheBackend | None = None,
        live_latency_ms: float = LIVE_FETCH_LATENCY_MS,
        hit_latency_ms: float = CACHE_HIT_LATENCY_MS,
    ) -> None:
        if ttl_s < 0:
            raise ValueError("ttl_s must be non-negative")
        self.ttl_s = ttl_s
        self.cache = cache or InMemoryCache()
        self.live_latency_ms = live_latency_ms
        self.hit_latency_ms = hit_latency_ms

    def handle(self, request: Request, fetch_fn: FetchFn) -> HandleResult:
        entry = self.cache.get(request.record_id)
        if entry is not None:
            age = request.timestamp - entry.stored_at
            if age <= self.ttl_s:
                return HandleResult(
                    record=entry.record,
                    fetched=False,
                    cache_hit=True,
                    data_age_s=age,
                    simulated_latency_ms=self.hit_latency_ms,
                )

        record = fetch_fn(request.record_id, request.timestamp)
        self.cache.set(request.record_id, record, request.timestamp)
        return HandleResult(
            record=record,
            fetched=True,
            cache_hit=False,
            data_age_s=0.0,
            simulated_latency_ms=self.live_latency_ms,
        )

    def describe(self) -> dict[str, object]:
        return {
            "name": self.name,
            "ttl_s": self.ttl_s,
            "live_latency_ms": self.live_latency_ms,
            "hit_latency_ms": self.hit_latency_ms,
        }
