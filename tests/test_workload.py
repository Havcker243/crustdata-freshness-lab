from freshness_lab.workload import WorkloadConfig, generate_workload


def test_workload_is_deterministic_and_sorted():
    cfg = WorkloadConfig(duration_s=3600, requests_per_second=5.0, seed=99)
    ids = [f"r{i}" for i in range(20)]
    a = generate_workload(cfg, ids)
    b = generate_workload(cfg, ids)
    assert [r.timestamp for r in a] == [r.timestamp for r in b]
    assert [r.record_id for r in a] == [r.record_id for r in b]
    assert all(a[i].timestamp <= a[i + 1].timestamp for i in range(len(a) - 1))


def test_workload_arrival_rate_is_in_ballpark():
    cfg = WorkloadConfig(duration_s=3600, requests_per_second=10.0, seed=1)
    reqs = generate_workload(cfg, ["r0"])
    # Expect ~36000 events in an hour at 10/s; allow a wide band.
    assert 30000 < len(reqs) < 42000


def test_zipf_is_more_skewed_than_uniform():
    ids = [f"r{i}" for i in range(50)]
    uniform = generate_workload(
        WorkloadConfig(duration_s=600, requests_per_second=20.0, distribution="uniform", seed=5),
        ids,
    )
    zipf = generate_workload(
        WorkloadConfig(duration_s=600, requests_per_second=20.0, distribution="zipf", zipf_alpha=1.5, seed=5),
        ids,
    )

    def _top_share(reqs):
        counts: dict[str, int] = {}
        for r in reqs:
            counts[r.record_id] = counts.get(r.record_id, 0) + 1
        return max(counts.values()) / len(reqs)

    assert _top_share(zipf) > _top_share(uniform)
