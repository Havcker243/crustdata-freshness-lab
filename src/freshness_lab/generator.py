"""Synthetic record generator and ground-truth change timeline.

The `World` owns ground truth: for any (record_id, field, time) it can report
the true value. Strategies cannot read the World's internals; they can only
`fetch(record_id, now)` which returns the current ground-truth snapshot and
costs one credit per fetched record.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import Iterable

from .models import ChangeEvent, Record, RecordSchema, RecordType
from .schemas import DEFAULT_SCHEMAS


def _poisson_change_times(rng: random.Random, mean_interval_s: float, horizon_s: float) -> list[float]:
    """Return change timestamps on (0, horizon_s] for a homogeneous Poisson process."""
    if mean_interval_s <= 0:
        raise ValueError("mean_interval_s must be positive")
    times: list[float] = []
    t = 0.0
    while True:
        u = rng.random() or 1e-12
        t += -mean_interval_s * math.log(u)
        if t > horizon_s:
            return times
        times.append(t)


def _initial_value(rng: random.Random, record_id: str, field_name: str) -> object:
    """Pick a reasonable initial value for a field."""
    if field_name in ("employee_count",):
        return rng.randint(5, 50_000)
    if field_name in ("open_jobs",):
        return rng.randint(0, 200)
    if field_name in ("name",):
        return f"Company-{record_id}"
    if field_name in ("full_name",):
        return f"Person-{record_id}"
    if field_name in ("current_title",):
        return rng.choice(["Software Engineer", "Product Manager", "Designer", "Data Scientist"])
    if field_name in ("current_company",):
        return f"Company-{rng.randint(1, 1000)}"
    return f"{field_name}-v0"


def _next_value(rng: random.Random, field_name: str, previous: object) -> object:
    """Perturb an existing value to simulate change."""
    if field_name == "employee_count" and isinstance(previous, int):
        delta = int(rng.gauss(0, max(1, previous * 0.05)))
        return max(1, previous + delta)
    if field_name == "open_jobs" and isinstance(previous, int):
        return max(0, previous + rng.randint(-10, 10))
    if field_name == "current_title":
        return rng.choice(["Software Engineer", "Senior Engineer", "Staff Engineer", "Engineering Manager"])
    if field_name == "current_company":
        return f"Company-{rng.randint(1, 1000)}"
    # For names, append a version suffix to make the change observable.
    return f"{previous}-r{rng.randint(1, 9999)}"


@dataclass
class World:
    """Ground-truth state of all records and their change timeline."""

    seed: int
    horizon_s: float
    schemas: dict[RecordType, RecordSchema] = field(default_factory=lambda: DEFAULT_SCHEMAS)
    records: dict[str, Record] = field(default_factory=dict)
    # Change timeline per (record_id, field), sorted by timestamp.
    _timeline: dict[tuple[str, str], list[ChangeEvent]] = field(default_factory=dict)
    # How far we have advanced ground truth (internal bookkeeping).
    _applied_idx: dict[tuple[str, str], int] = field(default_factory=dict)
    total_fetches: int = 0

    def generate(
        self,
        n_companies: int,
        n_people: int,
    ) -> None:
        """Populate the world with records and precompute their change timelines."""
        rng = random.Random(self.seed)
        all_specs: list[tuple[RecordType, int]] = [
            (RecordType.COMPANY, n_companies),
            (RecordType.PERSON, n_people),
        ]
        for rtype, count in all_specs:
            schema = self.schemas[rtype]
            for i in range(count):
                rid = f"{rtype.value}:{i:06d}"
                values: dict[str, object] = {}
                last_changed: dict[str, float] = {}
                for spec in schema.fields:
                    values[spec.name] = _initial_value(rng, rid, spec.name)
                    last_changed[spec.name] = 0.0
                    # Precompute the change timeline for this field.
                    times = _poisson_change_times(rng, spec.mean_change_interval_s, self.horizon_s)
                    events: list[ChangeEvent] = []
                    prev = values[spec.name]
                    for t in times:
                        nv = _next_value(rng, spec.name, prev)
                        events.append(ChangeEvent(timestamp=t, record_id=rid, field=spec.name, new_value=nv))
                        prev = nv
                    self._timeline[(rid, spec.name)] = events
                    self._applied_idx[(rid, spec.name)] = 0
                self.records[rid] = Record(
                    record_id=rid,
                    record_type=rtype,
                    values=values,
                    last_changed=last_changed,
                )

    def advance_to(self, now: float) -> None:
        """Apply any changes whose timestamp is <= now to ground truth."""
        for key, events in self._timeline.items():
            rid, fname = key
            i = self._applied_idx[key]
            while i < len(events) and events[i].timestamp <= now:
                ev = events[i]
                self.records[rid].values[fname] = ev.new_value
                self.records[rid].last_changed[fname] = ev.timestamp
                i += 1
            self._applied_idx[key] = i

    def fetch(self, record_id: str, now: float) -> Record:
        """Live retrieval: returns a snapshot of ground truth and costs one credit."""
        self.advance_to(now)
        self.total_fetches += 1
        r = self.records[record_id]
        # Return a shallow copy so callers can't mutate ground truth.
        return Record(
            record_id=r.record_id,
            record_type=r.record_type,
            values=dict(r.values),
            last_changed=dict(r.last_changed),
        )

    def ground_truth(self, record_id: str, now: float) -> Record:
        """Peek at ground truth without counting as a fetch (for metrics only)."""
        self.advance_to(now)
        r = self.records[record_id]
        return Record(
            record_id=r.record_id,
            record_type=r.record_type,
            values=dict(r.values),
            last_changed=dict(r.last_changed),
        )

    def record_ids(self, record_type: RecordType | None = None) -> Iterable[str]:
        if record_type is None:
            return list(self.records.keys())
        return [rid for rid, r in self.records.items() if r.record_type == record_type]
