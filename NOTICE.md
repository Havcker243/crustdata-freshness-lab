# Parked: Freshness Lab v0 scaffold

The code under `src/freshness_lab/`, `tests/`, and `scripts/check.ps1`
is the first (hypothesis) scaffold of this project — a synthetic
cache-refresh simulator. It is **parked, not deleted**, on 2026-12-03.

## Why parked

The research pass in `research/` showed that the hypothesis the
scaffold was built to test — that smart cache-refresh policies against
a B2B data provider would reduce credits and latency at a controlled
staleness — is largely answered by Crustdata's existing product:

- `updated_at` on every record
- Watcher API with 5 SLA tiers (1 / 3 / 7 / 14 / 30 day)
- `verified: true` on Contact Enrich (request-time re-check)
- Usage API (`/account/usage/summary`, `/events`, `/errors`)
- Internal adaptive refresh ("most active profiles refreshed daily")

See `research/recommendation.md` for the full argument.

## What replaces it

A person-profile freshness **benchmark** under
`benchmarks/person-freshness/`, modelled on the existing
`crustdata/benchmarks` repo's plug-in pattern. It measures per-provider
lag between verifiable real-world job changes and when each provider's
record reflects them. See `benchmarks/person-freshness/README.md`.

## If we ever come back

The scaffold is kept because its building blocks — `World` with
ground-truth state, `MetricsCollector`, the strategy registry — could
be reused if we later find a use case for a cache simulation that
the research did not anticipate. Do not build on top of it without
reconfirming the hypothesis against current evidence.
