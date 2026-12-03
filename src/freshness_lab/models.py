"""Core domain models for the simulator.

The simulator treats time as a monotonically increasing float measured in seconds
since experiment start. All timestamps in these models share that clock.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class RecordType(str, Enum):
    PERSON = "person"
    COMPANY = "company"


@dataclass
class FieldSpec:
    """How often a field changes and how expensive it is to fetch."""

    name: str
    mean_change_interval_s: float  # Poisson rate parameter (mean time between changes)


@dataclass
class RecordSchema:
    """The fields a record carries and their change behavior."""

    record_type: RecordType
    fields: tuple[FieldSpec, ...]


@dataclass
class Record:
    """A single simulated record (person or company)."""

    record_id: str
    record_type: RecordType
    values: dict[str, Any]
    # Per-field ground-truth last-change time (seconds since sim start).
    last_changed: dict[str, float]


@dataclass
class ChangeEvent:
    """A ground-truth change to one field of one record."""

    timestamp: float
    record_id: str
    field: str
    new_value: Any


@dataclass
class Request:
    """A customer request for a record."""

    timestamp: float
    record_id: str
    # Optional subset of fields the customer cares about; None = whole record.
    fields: tuple[str, ...] | None = None


@dataclass
class Response:
    """What a strategy returned for a request.

    `served_values` is the data the customer actually saw.
    `fetched` indicates whether the strategy issued a live fetch (costs credits).
    `cache_hit` is True when the strategy returned purely from its cache.
    `data_age_s` is the age of the served data at request time, averaged over fields.
    """

    request: Request
    served_values: dict[str, Any]
    fetched: bool
    cache_hit: bool
    data_age_s: float
    credits_spent: int
    # For stale-rate measurement: fields whose served value differs from ground truth.
    stale_fields: tuple[str, ...] = field(default_factory=tuple)
