"""End-to-end pipeline tests using the mock provider and the fixture ground truth."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src import collect, score  # noqa: E402  (sys.path manipulation)
from src.ground_truth import load_events  # noqa: E402
from src.providers import mock as mock_provider  # noqa: E402
from src.providers.base import validate_record  # noqa: E402


@pytest.fixture
def mock_run(tmp_path, monkeypatch):
    """Collect + score the mock provider in a temp data root; return a helper."""

    # Point every module that reads data root at tmp_path.
    monkeypatch.setattr(collect, "_data_root", lambda: tmp_path)
    monkeypatch.setattr(score, "_data_root", lambda: tmp_path)

    # Copy the fixture ground truth into the temp root.
    gt_src = ROOT / "data" / "ground_truth" / "yc_batch_roster" / "events.jsonl"
    gt_dst = tmp_path / "ground_truth" / "yc_batch_roster" / "events.jsonl"
    gt_dst.parent.mkdir(parents=True, exist_ok=True)
    gt_dst.write_text(gt_src.read_text(encoding="utf-8"), encoding="utf-8")

    def run(run_date: str):
        collect.collect("mock", "yc_batch_roster", run_date)
        return score.score_provider("mock", "yc_batch_roster", run_date)

    return run


def test_fixture_is_three_events():
    events = load_events(ROOT / "data", "yc_batch_roster")
    assert len(events) == 3
    for event in events:
        assert event.source == "yc_batch_roster"
        assert event.event_type == "role_start"


def test_before_mock_lag_nothing_is_reflected(mock_run):
    report = mock_run("2026-01-22")
    assert report["panel_size"] == 3
    assert report["matched"] == 3
    assert report["reflected_within_7d"] == 0.0
    assert report["reflected_within_30d"] == 0.0
    assert report["reflected_within_90d"] == 0.0
    assert report["lag_p50_days"] is None
    assert report["lag_p90_days"] is None


def test_at_mock_lag_everything_is_reflected_within_7d(mock_run):
    report = mock_run("2026-01-27")
    assert report["reflected_within_7d"] == 1.0
    assert report["reflected_within_30d"] == 1.0
    assert report["reflected_within_90d"] == 1.0
    assert report["lag_p50_days"] == 7
    assert report["lag_p90_days"] == 7
    # All three events are reflected.
    reflected = [e for e in report["per_event"] if e.get("reflected")]
    assert len(reflected) == 3


def test_after_mock_lag_lag_is_measured_from_event_date(mock_run):
    report = mock_run("2026-02-25")
    # 36 days after the event date on the fixture.
    assert report["reflected_within_7d"] == 0.0
    assert report["reflected_within_30d"] == 0.0
    assert report["reflected_within_90d"] == 1.0
    assert report["lag_p50_days"] == 36
    assert report["lag_p90_days"] == 36


def test_mock_provider_parse_validates():
    event = {
        "type": "role_start",
        "event_date": "2026-01-20",
        "to_company": {"name": "Fixture AI", "domain": "fixtureai.example"},
        "to_title": "Founder",
    }
    envelope = mock_provider.fetch({"name": "X"}, run_date="2026-02-01", event=event)
    record = mock_provider.parse(envelope)
    validate_record(record)
    assert record.matched is True
    assert record.current is not None
    assert record.current.company_name == "Fixture AI"


def test_collect_is_idempotent(mock_run, tmp_path):
    report_a = mock_run("2026-01-27")
    report_b = mock_run("2026-01-27")
    assert report_a["reflected_within_7d"] == report_b["reflected_within_7d"]
    # Collecting twice should not re-fetch; the cached files are kept.
    raw_dir = tmp_path / "raw" / "mock" / "2026-01-27"
    assert len(list(raw_dir.glob("*.json"))) == 3


def test_score_handles_missing_raw(mock_run, tmp_path, monkeypatch):
    # Remove one raw file before scoring; the scorer should record it as missing.
    report = mock_run("2026-01-27")
    raw_dir = tmp_path / "raw" / "mock" / "2026-01-27"
    files = sorted(raw_dir.glob("*.json"))
    files[0].unlink()
    report = score.score_provider("mock", "yc_batch_roster", "2026-01-27")
    missing = [e for e in report["per_event"] if e.get("missing")]
    assert len(missing) == 1
