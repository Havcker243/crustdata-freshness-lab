"""No-cache strategy: always fetch live. Baseline for maximum freshness, maximum cost."""

from __future__ import annotations

from ..models import Request
from .base import FetchFn, HandleResult, Strategy

LIVE_FETCH_LATENCY_MS = 450.0  # approximate live-enrichment latency


class NoCacheStrategy(Strategy):
    name = "no_cache"

    def __init__(self, live_latency_ms: float = LIVE_FETCH_LATENCY_MS) -> None:
        self.live_latency_ms = live_latency_ms

    def handle(self, request: Request, fetch_fn: FetchFn) -> HandleResult:
        record = fetch_fn(request.record_id, request.timestamp)
        return HandleResult(
            record=record,
            fetched=True,
            cache_hit=False,
            data_age_s=0.0,
            simulated_latency_ms=self.live_latency_ms,
        )

    def describe(self) -> dict[str, object]:
        return {"name": self.name, "live_latency_ms": self.live_latency_ms}
