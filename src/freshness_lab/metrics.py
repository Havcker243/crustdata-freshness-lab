"""Metrics collection and summary.

The collector aggregates per-response observations and exposes a single
`summary()` call that produces the comparison numbers for one experiment.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np

from .models import Record, Request
from .strategies.base import HandleResult

CREDITS_PER_FETCH = 1


@dataclass
class ExperimentSummary:
    strategy: str
    total_requests: int
    cache_hits: int
    hit_rate: float
    fetches: int
    credits: int
    stale_responses: int
    stale_rate: float
    avg_data_age_s: float
    p50_latency_ms: float
    p95_latency_ms: float
    avg_change_detection_delay_s: float
    strategy_config: dict[str, Any] = field(default_factory=dict)

    def as_row(self) -> dict[str, Any]:
        return {
            "strategy": self.strategy,
            "requests": self.total_requests,
            "hit_rate": round(self.hit_rate, 4),
            "stale_rate": round(self.stale_rate, 4),
            "avg_age_s": round(self.avg_data_age_s, 2),
            "p50_ms": round(self.p50_latency_ms, 2),
            "p95_ms": round(self.p95_latency_ms, 2),
            "credits": self.credits,
            "detect_delay_s": round(self.avg_change_detection_delay_s, 2),
        }


class MetricsCollector:
    """Accumulates one observation per served request."""

    def __init__(self, strategy_name: str, strategy_config: dict[str, Any]) -> None:
        self.strategy_name = strategy_name
        self.strategy_config = strategy_config
        self._hits = 0
        self._fetches = 0
        self._stale = 0
        self._ages: list[float] = []
        self._latencies: list[float] = []
        # Change-detection delay: for each real ground-truth change the strategy
        # eventually observes, how long between change time and observation.
        self._detection_delays: list[float] = []

    def record(self, request: Request, result: HandleResult, ground_truth: Record) -> None:
        self._latencies.append(result.simulated_latency_ms)
        self._ages.append(result.data_age_s)
        if result.cache_hit:
            self._hits += 1
        if result.fetched:
            self._fetches += 1
            # On a fresh fetch, record detection delay per changed field:
            # how long between the ground-truth last_changed and this observation.
            for fname in ground_truth.values:
                lc = ground_truth.last_changed.get(fname, 0.0)
                if lc > 0.0:
                    self._detection_delays.append(max(0.0, request.timestamp - lc))

        # Compare served values to ground truth to tag stale responses.
        served = result.record.values
        truth = ground_truth.values
        if any(served.get(k) != truth.get(k) for k in truth):
            self._stale += 1

    def summary(self) -> ExperimentSummary:
        total = len(self._latencies)
        hit_rate = (self._hits / total) if total else 0.0
        stale_rate = (self._stale / total) if total else 0.0
        avg_age = float(np.mean(self._ages)) if self._ages else 0.0
        p50 = float(np.percentile(self._latencies, 50)) if self._latencies else 0.0
        p95 = float(np.percentile(self._latencies, 95)) if self._latencies else 0.0
        avg_delay = float(np.mean(self._detection_delays)) if self._detection_delays else 0.0
        return ExperimentSummary(
            strategy=self.strategy_name,
            total_requests=total,
            cache_hits=self._hits,
            hit_rate=hit_rate,
            fetches=self._fetches,
            credits=self._fetches * CREDITS_PER_FETCH,
            stale_responses=self._stale,
            stale_rate=stale_rate,
            avg_data_age_s=avg_age,
            p50_latency_ms=p50,
            p95_latency_ms=p95,
            avg_change_detection_delay_s=avg_delay,
            strategy_config=self.strategy_config,
        )
