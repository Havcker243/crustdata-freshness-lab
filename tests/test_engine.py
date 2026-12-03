from freshness_lab.experiments import ComparisonConfig, run_comparison


def test_comparison_runs_and_produces_contrasting_numbers():
    cfg = ComparisonConfig(
        seed=42,
        duration_s=24 * 3600,
        n_companies=20,
        n_people=20,
        requests_per_second=5.0,
        distribution="zipf",
        fixed_ttl_s=3600.0,
    )
    results = run_comparison(cfg)
    assert len(results) == 2

    summaries = {r.summary.strategy: r.summary for r in results}
    no_cache = summaries["no_cache"]
    fixed_ttl = summaries["fixed_ttl"]

    # No-cache: every request is a fetch, hit rate 0, zero age.
    assert no_cache.cache_hits == 0
    assert no_cache.fetches == no_cache.total_requests
    assert no_cache.avg_data_age_s == 0.0

    # Fixed-TTL should serve at least some hits and therefore spend fewer credits.
    assert fixed_ttl.cache_hits > 0
    assert fixed_ttl.credits < no_cache.credits

    # Both saw the same workload.
    assert no_cache.total_requests == fixed_ttl.total_requests
