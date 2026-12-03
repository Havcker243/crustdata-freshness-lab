"""Load ground-truth events from the committed data directory.

A source lives under ``data/ground_truth/<source>/events.jsonl``.
Each line is one JSON object conforming to ``SCHEMA.md``.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator


EVENT_TYPES = frozenset({"role_start", "role_end", "title_change", "employer_change"})


@dataclass(frozen=True)
class GroundTruthEvent:
    event_id: str
    source: str
    source_version: str
    person: dict
    event: dict
    evidence_urls: tuple[str, ...]
    raw: dict = field(repr=False)

    @property
    def event_date(self) -> str:
        return self.event["event_date"]

    @property
    def event_type(self) -> str:
        return self.event["type"]


def load_events(root: Path, source: str) -> list[GroundTruthEvent]:
    """Load every event for ``source`` under ``root/ground_truth/<source>/``."""
    path = root / "ground_truth" / source / "events.jsonl"
    if not path.exists():
        raise FileNotFoundError(f"ground-truth file missing: {path}")

    events: list[GroundTruthEvent] = []
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{lineno}: invalid JSON: {exc}") from exc

        _validate(obj, path, lineno)
        events.append(
            GroundTruthEvent(
                event_id=obj["event_id"],
                source=obj["source"],
                source_version=obj["source_version"],
                person=obj["person"],
                event=obj["event"],
                evidence_urls=tuple(obj["evidence_urls"]),
                raw=obj,
            )
        )
    return events


def _validate(obj: dict, path: Path, lineno: int) -> None:
    missing = [k for k in ("event_id", "source", "source_version", "person", "event", "evidence_urls") if k not in obj]
    if missing:
        raise ValueError(f"{path}:{lineno}: missing required keys: {missing}")
    if obj["event"].get("type") not in EVENT_TYPES:
        raise ValueError(
            f"{path}:{lineno}: event.type must be one of {sorted(EVENT_TYPES)}, got {obj['event'].get('type')!r}"
        )
    if "event_date" not in obj["event"]:
        raise ValueError(f"{path}:{lineno}: event.event_date is required")
    if not obj["evidence_urls"]:
        raise ValueError(f"{path}:{lineno}: evidence_urls must not be empty")


def iter_sources(root: Path) -> Iterator[str]:
    """Yield each source name present under ``root/ground_truth/``."""
    base = root / "ground_truth"
    if not base.exists():
        return
    for child in sorted(base.iterdir()):
        if (child / "events.jsonl").exists():
            yield child.name
