"""Run a collection pass: for each provider, fetch each person once at ``run_date``.

Writes one JSON per (provider, person) under
``data/raw/<provider>/<run_date>/<event_id>.json``. Re-running does not
re-fetch if the file already exists, so the loop is cheap to resume.
"""
from __future__ import annotations

import argparse
import importlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from .ground_truth import GroundTruthEvent, load_events


PROVIDERS_PACKAGE = "src.providers"


def _data_root() -> Path:
    return Path(__file__).resolve().parents[1] / "data"


def _load_provider(name: str):
    module = importlib.import_module(f"{PROVIDERS_PACKAGE}.{name}")
    if not hasattr(module, "fetch") or not hasattr(module, "parse"):
        raise ImportError(f"provider '{name}' must expose fetch() and parse()")
    return module


def _raw_path(provider: str, run_date: str, event_id: str) -> Path:
    return _data_root() / "raw" / provider / run_date / f"{event_id}.json"


def collect(
    provider_name: str,
    source: str,
    run_date: str,
    force: bool = False,
    limit: int | None = None,
    extra_fetch_kwargs: dict[str, Any] | None = None,
) -> list[Path]:
    """Fetch every event in ``source`` from ``provider_name`` at ``run_date``.

    Returns the list of written file paths.
    """
    provider = _load_provider(provider_name)
    events = load_events(_data_root(), source)
    if limit is not None:
        events = events[:limit]

    written: list[Path] = []
    for event in events:
        out = _raw_path(provider_name, run_date, event.event_id)
        if out.exists() and not force:
            written.append(out)
            continue

        kwargs = dict(extra_fetch_kwargs or {})
        envelope = provider.fetch(event.person, run_date=run_date, event=event.event, **kwargs)
        _ = provider.parse(envelope)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(envelope, indent=2) + "\n", encoding="utf-8")
        written.append(out)
    return written


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Collect provider responses for a run_date.")
    ap.add_argument("--provider", required=True, help="Provider module name under src/providers/")
    ap.add_argument("--source", default="yc_batch_roster", help="Ground-truth source name")
    ap.add_argument("--run-date", default=datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--force", action="store_true", help="Re-fetch even if cached response exists")
    args = ap.parse_args(argv)

    written = collect(
        provider_name=args.provider,
        source=args.source,
        run_date=args.run_date,
        force=args.force,
        limit=args.limit,
    )
    print(f"wrote {len(written)} file(s) to data/raw/{args.provider}/{args.run_date}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
