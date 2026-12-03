"""Provider interface for the person-freshness benchmark.

A provider module under ``src/providers/`` exposes ``fetch(person, run_date)``
and ``parse(envelope)`` as free functions. ``base`` only defines the data
types every provider's ``parse`` must return.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Optional


@dataclass
class Employment:
    title: Optional[str]
    company_name: Optional[str]
    company_domain: Optional[str]
    start_date: Optional[str]
    end_date: Optional[str]


@dataclass
class ProviderCost:
    unit: str
    amount: float


@dataclass
class ProviderMeta:
    latency_ms: Optional[int] = None
    response_received_at: Optional[str] = None
    notes: Optional[str] = None


@dataclass
class PersonRecord:
    provider: str
    fetched_at: str
    matched: bool
    match_status: str
    current: Optional[Employment]
    past: list[Employment]
    updated_at: Optional[str]
    cost: ProviderCost
    meta: ProviderMeta = field(default_factory=ProviderMeta)

    def to_dict(self) -> dict:
        return {
            "provider": self.provider,
            "fetched_at": self.fetched_at,
            "matched": self.matched,
            "match_status": self.match_status,
            "current": asdict(self.current) if self.current else None,
            "past": [asdict(p) for p in self.past],
            "updated_at": self.updated_at,
            "cost": asdict(self.cost),
            "meta": asdict(self.meta),
        }


MATCH_STATUSES = frozenset({"matched", "not_found", "redacted"})


def validate_record(record: PersonRecord) -> None:
    if record.match_status not in MATCH_STATUSES:
        raise ValueError(
            f"match_status must be one of {sorted(MATCH_STATUSES)}, got {record.match_status!r}"
        )
    if record.matched and record.match_status != "matched":
        raise ValueError("matched=True requires match_status='matched'")
    if not record.matched and record.match_status == "matched":
        raise ValueError("matched=False requires match_status in {not_found, redacted}")
