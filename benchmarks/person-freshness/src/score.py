"""Score provider responses against ground-truth events.

For each provider, read every cached response under
``data/raw/<provider>/*/``, line them up with the events in the
ground-truth source, and compute the per-run freshness metrics.

Output: ``data/scored/<run_date>/<provider>.json``, one per run.
"""
from __future__ import annotations

import argparse
import importlib
import json
import statistics
from datetime import date, datetime
from pathlib import Path

from .ground_truth import GroundTruthEvent, load_events
from .providers.base import PersonRecord, validate_record


PROVIDERS_PACKAGE = "src.providers"


def _data_root() -> Path:
    return Path(__file__).resolve().parents[1] / "data"


def _parse_date(s: str) -> date:
    return datetime.strptime(s, "%Y-%m-%d").date()


def _reflects_event(record: PersonRecord, event: dict) -> bool:
    if not record.matched or record.current is None:
        return False

    to_company = event.get("to_company") or {}
    want_name = (to_company.get("name") or "").strip().lower()
    want_domain = (to_company.get("domain") or "").strip().lower()
    have_name = (record.current.company_name or "").strip().lower()
    have_domain = (record.current.company_domain or "").strip().lower()

    if event["type"] == "role_start":
        return (want_name and want_name == have_name) or (want_domain and want_domain == have_domain)
    if event["type"] == "title_change":
        return (event.get("to_title") or "").strip().lower() == (record.current.title or "").strip().lower()
    if event["type"] == "role_end":
        return record.current is None or record.current.end_date is not None
    if event["type"] == "employer_change":
        return (want_name and want_name == have_name) or (want_domain and want_domain == have_domain)
    return False


def score_provider(provider_name: str, source: str, run_date: str) -> dict:
    provider_mod = importlib.import_module(f"{PROVIDERS_PACKAGE}.{provider_name}")
    events = load_events(_data_root(), source)
    per_event: list[dict] = []
    matched = 0
    reflected = 0
    lag_days: list[int] = []
    reflected_7 = 0
    reflected_30 = 0
    reflected_90 = 0
    cost_total = 0.0
    cost_unit = "credits"
    run_date_date = _parse_date(run_date)

    for event in events:
        raw_path = _data_root() / "raw" / provider_name / run_date / f"{event.event_id}.json"
        if not raw_path.exists():
            per_event.append({"event_id": event.event_id, "missing": True})
            continue

        envelope = json.loads(raw_path.read_text(encoding="utf-8"))
        record = provider_mod.parse(envelope)
        validate_record(record)
        cost_total += record.cost.amount
        cost_unit = record.cost.unit

        if record.matched:
            matched += 1

        reflects = _reflects_event(record, event.event)
        event_entry = {
            "event_id": event.event_id,
            "matched": record.matched,
            "reflected": reflects,
            "reflected_at": run_date if reflects else None,
            "lag_days": None,
        }

        if reflects:
            reflected += 1
            lag = (run_date_date - _parse_date(event.event_date)).days
            event_entry["lag_days"] = lag
            lag_days.append(lag)
            if lag <= 7:
                reflected_7 += 1
            if lag <= 30:
                reflected_30 += 1
            if lag <= 90:
                reflected_90 += 1

        per_event.append(event_entry)

    panel_size = len(events)
    report = {
        "provider": provider_name,
        "run_date": run_date,
        "panel_size": panel_size,
        "matched": matched,
        "reflected_within_7d": _ratio(reflected_7, panel_size),
        "reflected_within_30d": _ratio(reflected_30, panel_size),
        "reflected_within_90d": _ratio(reflected_90, panel_size),
        "lag_p50_days": _percentile(lag_days, 50),
        "lag_p90_days": _percentile(lag_days, 90),
        "cost_total": cost_total,
        "cost_unit": cost_unit,
        "per_event": per_event,
    }
    return report


def _ratio(num: int, denom: int) -> float:
    return round(num / denom, 4) if denom else 0.0


def _percentile(values: list[int], p: int) -> int | None:
    if not values:
        return None
    if len(values) == 1:
        return values[0]
    values_sorted = sorted(values)
    # inclusive interpolation, matching numpy's default
    k = (len(values_sorted) - 1) * (p / 100.0)
    lo = int(k)
    hi = min(lo + 1, len(values_sorted) - 1)
    frac = k - lo
    return int(round(values_sorted[lo] + (values_sorted[hi] - values_sorted[lo]) * frac))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Score a run.")
    ap.add_argument("--provider", required=True)
    ap.add_argument("--source", default="yc_batch_roster")
    ap.add_argument("--run-date", required=True)
    args = ap.parse_args(argv)

    report = score_provider(args.provider, args.source, args.run_date)
    out = _data_root() / "scored" / args.run_date / f"{args.provider}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
