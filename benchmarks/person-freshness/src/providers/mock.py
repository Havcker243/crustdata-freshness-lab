"""Deterministic mock provider for the dry-run pipeline.

Pretends to be a provider whose records lag the ground truth by a
fixed number of days configured via the ``lag_days`` key in the
person dict's ``_mock`` block. This is only used in tests and in
the no-API dry run; it is never shipped as a real provider.
"""
from __future__ import annotations

from datetime import datetime, timezone, timedelta
from typing import Any

from .base import Employment, PersonRecord, ProviderCost, ProviderMeta


PROVIDER_NAME = "mock"


def fetch(person: dict, run_date: str, event: dict | None = None, lag_days: int = 7) -> dict:
    """Return a raw envelope mimicking a provider response.

    ``run_date`` is ISO date. If ``event`` is supplied, the mock reflects
    the post-event state only when ``run_date >= event_date + lag_days``.
    """
    run = _parse_date(run_date)
    reflects_event = False
    if event is not None:
        threshold = _parse_date(event["event_date"]) + timedelta(days=lag_days)
        reflects_event = run >= threshold

    current: dict[str, Any] | None
    if event is not None and reflects_event:
        to_company = event["to_company"]
        current = {
            "title": event.get("to_title"),
            "company_name": to_company["name"],
            "company_domain": to_company.get("domain"),
            "start_date": event["event_date"],
            "end_date": None,
        }
    elif event is not None and event.get("from_company"):
        current = {
            "title": "Previous Role",
            "company_name": event["from_company"]["name"],
            "company_domain": event["from_company"].get("domain"),
            "start_date": None,
            "end_date": None,
        }
    else:
        current = None

    return {
        "provider": PROVIDER_NAME,
        "fetched_at": _now_iso(),
        "matched": True,
        "match_status": "matched",
        "current": current,
        "past": [],
        "updated_at": run_date + "T00:00:00Z",
        "cost": {"unit": "credits", "amount": 1.0},
        "meta": {"latency_ms": 10, "response_received_at": _now_iso(), "notes": None},
    }


def parse(envelope: dict) -> PersonRecord:
    current = None
    if envelope.get("current"):
        c = envelope["current"]
        current = Employment(
            title=c.get("title"),
            company_name=c.get("company_name"),
            company_domain=c.get("company_domain"),
            start_date=c.get("start_date"),
            end_date=c.get("end_date"),
        )
    return PersonRecord(
        provider=envelope["provider"],
        fetched_at=envelope["fetched_at"],
        matched=envelope["matched"],
        match_status=envelope["match_status"],
        current=current,
        past=[],
        updated_at=envelope.get("updated_at"),
        cost=ProviderCost(**envelope["cost"]),
        meta=ProviderMeta(**envelope["meta"]),
    )


def _parse_date(s: str):
    return datetime.strptime(s, "%Y-%m-%d").date()


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
