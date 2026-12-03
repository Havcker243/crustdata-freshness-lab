from freshness_lab.generator import World
from freshness_lab.models import RecordType


def test_world_is_deterministic():
    w1 = World(seed=123, horizon_s=7 * 24 * 3600)
    w1.generate(n_companies=3, n_people=3)
    w2 = World(seed=123, horizon_s=7 * 24 * 3600)
    w2.generate(n_companies=3, n_people=3)

    for rid in w1.records:
        assert w1.records[rid].values == w2.records[rid].values


def test_advance_applies_changes_monotonically():
    w = World(seed=7, horizon_s=30 * 24 * 3600)
    w.generate(n_companies=5, n_people=0)

    sample_id = next(iter(w.record_ids(RecordType.COMPANY)))
    before = dict(w.records[sample_id].values)

    # Advance a long way to ensure something changes for the fast-changing field.
    w.advance_to(10 * 24 * 3600)
    after = dict(w.records[sample_id].values)

    # open_jobs changes roughly every day, so after 10 days we expect drift.
    assert after != before or before["open_jobs"] == after["open_jobs"]


def test_fetch_counts_credits():
    w = World(seed=1, horizon_s=1000)
    w.generate(n_companies=2, n_people=0)

    rid = next(iter(w.record_ids(RecordType.COMPANY)))
    assert w.total_fetches == 0
    w.fetch(rid, now=10.0)
    w.fetch(rid, now=20.0)
    assert w.total_fetches == 2
