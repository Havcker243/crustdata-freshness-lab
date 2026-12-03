"""Cache backend abstraction.

An in-memory implementation is provided for Phase 1+2 experiments. A Redis
backend will be added in a later phase; the interface stays the same.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from .models import Record


@dataclass
class CacheEntry:
    record: Record
    stored_at: float  # sim time when this snapshot was stored


class CacheBackend(Protocol):
    def get(self, record_id: str) -> CacheEntry | None: ...
    def set(self, record_id: str, record: Record, now: float) -> None: ...
    def invalidate(self, record_id: str) -> None: ...


class InMemoryCache:
    """A dict-backed cache; sufficient for the single-process simulator."""

    def __init__(self) -> None:
        self._store: dict[str, CacheEntry] = {}

    def get(self, record_id: str) -> CacheEntry | None:
        return self._store.get(record_id)

    def set(self, record_id: str, record: Record, now: float) -> None:
        self._store[record_id] = CacheEntry(record=record, stored_at=now)

    def invalidate(self, record_id: str) -> None:
        self._store.pop(record_id, None)
