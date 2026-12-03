"""Strategy abstract interface.

A Strategy sees only what a real system would see: requests and the records
returned by its own fetch calls. It never reads ground truth directly.

`fetch_fn` is injected so the engine can measure fetches and simulate latency.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Callable

from ..models import Record, Request


FetchFn = Callable[[str, float], Record]
"""(record_id, now_s) -> live record snapshot. Costs one credit per call."""


@dataclass
class HandleResult:
    """What a strategy returns to the engine for one request."""

    record: Record
    fetched: bool
    cache_hit: bool
    data_age_s: float
    simulated_latency_ms: float


class Strategy(ABC):
    name: str = "base"

    @abstractmethod
    def handle(self, request: Request, fetch_fn: FetchFn) -> HandleResult:
        """Serve a request; decide whether to use cached data or refresh."""

    def describe(self) -> dict[str, object]:
        """Return a JSON-serializable description of this strategy's config."""
        return {"name": self.name}
