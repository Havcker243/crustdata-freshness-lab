"""Measure first-observed lag across stored provider snapshots."""

from __future__ import annotations

import argparse
import json
from datetime import date

from .ground_truth import load_events
from .score import _data_root, score_provider


def score_history(provider: str, source: str, through: date | None = None) -> dict:
    root = _data_root()
    events = load_events(root, source)
    runs = []
    for child in (root / "raw" / provider).glob("*"):
        if not child.is_dir():
            continue
        try:
            run_date = date.fromisoformat(child.name)
        except ValueError:
            continue
        if child.name != run_date.isoformat() or (through and run_date > through):
            continue
        runs.append(run_date)

    observations: dict[str, list[tuple[date, bool]]] = {event.event_id: [] for event in events}
    for run in sorted(runs):
        scored = score_provider(provider, source, run.isoformat())
        for row in scored["per_event"]:
            if not row.get("missing"):
                observations[row["event_id"]].append((run, bool(row["reflected"])))

    results = []
    for event in events:
        effective = date.fromisoformat(event.event_date)
        observed = observations[event.event_id]
        eligible = [(run, reflected) for run, reflected in observed if run >= effective]
        first = next((run for run, reflected in eligible if reflected), None)
        last_nonmatch = max(
            (run for run, reflected in eligible if not reflected and (first is None or run < first)),
            default=None,
        )
        results.append({
            "event_id": event.event_id,
            "effective_date": event.event_date,
            "first_observed_date": first.isoformat() if first else None,
            "first_observed_lag_days": (first - effective).days if first else None,
            "last_prior_nonmatch_date": last_nonmatch.isoformat() if last_nonmatch else None,
            "early_match_dates": [run.isoformat() for run, reflected in observed if run < effective and reflected],
            "post_event_checks": len(eligible),
        })

    return {
        "provider": provider,
        "source": source,
        "runs": [run.isoformat() for run in sorted(runs)],
        "events": results,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", required=True)
    parser.add_argument("--source", default="yc_batch_roster")
    parser.add_argument("--through", type=date.fromisoformat)
    args = parser.parse_args()
    print(json.dumps(score_history(args.provider, args.source, args.through), indent=2))


if __name__ == "__main__":
    main()
