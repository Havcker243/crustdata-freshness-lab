"""Print the comparison table across providers for a given run_date."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def _data_root() -> Path:
    return Path(__file__).resolve().parents[1] / "data"


COLUMNS = [
    ("provider", "provider", "<10"),
    ("matched", "matched", ">7"),
    ("w7", "reflected_within_7d", ">7"),
    ("w30", "reflected_within_30d", ">7"),
    ("w90", "reflected_within_90d", ">7"),
    ("p50", "lag_p50_days", ">5"),
    ("p90", "lag_p90_days", ">5"),
    ("cost", "cost_total", ">8"),
    ("unit", "cost_unit", "<8"),
]


def _format(value, fmt: str) -> str:
    if value is None:
        return format("-", fmt)
    if isinstance(value, float):
        return format(f"{value:.3f}", fmt)
    return format(str(value), fmt)


def report(run_date: str) -> int:
    folder = _data_root() / "scored" / run_date
    if not folder.exists():
        print(f"no scored data for {run_date}: {folder} does not exist")
        return 1
    rows = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(folder.glob("*.json"))]
    if not rows:
        print(f"no scored data for {run_date}")
        return 1

    header = "  ".join(format(label, fmt) for label, _, fmt in COLUMNS)
    print(f"Person-profile freshness benchmark — run {run_date}")
    print(header)
    print("-" * len(header))
    for row in rows:
        print("  ".join(_format(row.get(key), fmt) for _, key, fmt in COLUMNS))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Report a run.")
    ap.add_argument("--run-date", required=True)
    args = ap.parse_args(argv)
    return report(args.run_date)


if __name__ == "__main__":
    raise SystemExit(main())
