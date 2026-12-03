# Recommendation

## TL;DR

**Pivot from the original Freshness Lab to Candidate B: a public,
reproducible person-profile freshness benchmark** that measures how
fast each major provider reflects real-world job changes, published
as a new track in `crustdata/benchmarks`. Treat candidates A and C as
possible follow-ons after B produces the measurement.

## Why B over A and C

| Criterion | A (SLA optimizer) | B (freshness benchmark) | C (cost-aware SDK) |
| --- | --- | --- | --- |
| Pain is evidenced by direct customer voice | Inferred from pricing | **Explicit (Appsmith, Reddit)** | Inferred from pricing |
| Crustdata-friendly | Ambiguous (revenue tension) | **Clearly yes (they already ship benchmarks they win)** | Ambiguous |
| Public ground-truth exists | Depends on customer data | **Yes (YC rosters, SEC Form 4, GitHub-verified moves)** | N/A |
| Fits an existing Crustdata open-source pattern | No upstream path | **Yes (crustdata/benchmarks has a plug-in contract)** | Loosely (crustdata/tools, templates) |
| Measurable outcome is simple to state | Dollar savings (depends on per-customer data) | **Median lag in days per provider, per field** | Spend reduction on a fixed workload |
| Negative result is informative | Yes | **Yes — if Crustdata doesn't lead, that's a story too** | Yes |
| Risk of being duplicated / obsoleted | Medium | Low | Medium (any vendor could ship an SDK) |

## Why the pivot from the original Freshness Lab is justified

The original premise — a cache-freshness simulator for consumers of a
slow B2B provider — was answered negatively by three independent
pieces of evidence:

1. **Crustdata has shipped the primitives**: `updated_at` on every
   record, Watcher API with 5 SLA tiers, `verified: true` on contact
   enrich, Usage API, `X-Credits-Used` header on every response.
   [sources/01-03]
2. **Crustdata already runs internal adaptive refresh**: "most active
   profiles refreshed as often as every day"; `not_found` identifiers
   from customer queries are queued for enrichment. [sources/03, 04]
3. **Customer complaints are not about caching**; they are about the
   gap between marketed "real-time" and observed per-record staleness
   on specific products (flat-file bulk, indexed enrichment).
   [sources/07]

The useful framing is not **"help a customer cache better"** but
**"help a customer, prospect, or the market measure the real freshness
distribution of each provider"**. That is Candidate B.

## Candidate B — concrete scope

### What it is

A new benchmark track in `crustdata/benchmarks`, following the existing
Python-stdlib + plug-in-provider pattern, that measures per-provider
lag between a verifiable real-world job change and when that change
appears in the provider's record.

### Ground-truth sources (pick 1–2 to start)

- **YC batch rosters**. `startupschool.org` / `ycdb.co` publish each
  batch with founder names and start dates. A founder who was "joined
  YC Fall 2026 batch, 2026-08-04" on day 0 has a verifiable role
  transition at that date. Reproducible from the public list.
- **SEC Form 4 and 8-K officer changes**. Reg filings have a
  machine-readable date when an officer takes/leaves a role. Covers
  listed companies.
- **GitHub-verified employer moves**. `commits.user.employer` field
  changes on a stable email. Covers a narrow slice (engineers) but is
  fully public and machine-verifiable.

### Metric

For each (provider, entity, change-event) triple:
- `lag_days = provider_updated_at - real_world_event_date`
- Report median, p50, p90, p95 per provider.
- Also report "share of entities whose change was reflected within N
  days" for N in {1, 3, 7, 14, 30}.

### Providers (same as existing benchmark)

Crustdata, Coresignal, PDL, Clay, Proxycurl, ZoomInfo — same set
Crustdata already benchmarks against elsewhere.

### Deliverables

1. New folder `person-freshness-benchmark/` under the Crustdata
   benchmarks repo, with the same `fetch`/`parse` plug-in contract.
2. Script to collect ground truth from the chosen source(s).
3. Scoring + reporting scripts, identical pattern to the two existing
   tracks.
4. A one-page README table with the headline numbers.
5. Methodology notes documenting the ground-truth derivation.

### Prove-it tests (the standard's "Does it actually work?")

- Run end-to-end on a 100-entity sample with YC batch roster ground
  truth, 2 providers, show the full pipeline.
- Replicate the run on a second machine with only the API keys and the
  committed data to prove reproducibility (criterion from `sources/05`).
- If Crustdata leads the medians, the story is self-consistent with
  their public positioning. If they don't, publish anyway — negative
  results are valid. (Per the standard this project set.)

### What this project's existing scaffold becomes

The code already in `src/freshness_lab/` was built for a different
problem (cache simulation). It does not carry over cleanly:

- `WorkloadGenerator` (synthetic Poisson arrivals) → not needed; we use
  real entities.
- `World` with synthetic change intervals → replaced by real ground
  truth.
- Strategies (`NoCacheStrategy`, `FixedTTLStrategy`) → not needed.
- `MetricsCollector` / `ExperimentSummary` → shape is wrong; we need
  per-entity lag, not rolling hit/miss metrics.

**Proposed disposition of the existing code**: keep it on `main` as a
reference tag `freshness-lab-v0-hypothesis`, then start the benchmark
work under a new `person-freshness-benchmark/` folder. Nothing is
deleted; but we don't build on top of an abandoned hypothesis.

## Decision we need from the user

- Confirm the pivot to Candidate B.
- Pick the first ground-truth source (YC rosters is lowest-cost;
  SEC Form 4 is most defensible; GitHub is narrowest but most
  verifiable).
- Confirm the upstream target — contribute to `crustdata/benchmarks`
  from the start, or build it as a separate repo first and offer it
  upstream once the methodology is solid.

## What we deliberately set aside

- Candidate A (SLA optimizer) and Candidate C (cost-aware SDK) remain
  viable follow-ons; both become easier to scope once we have the
  per-field freshness distribution from B.
- The original Freshness Lab scaffold stays as a reference but is not
  the project going forward.
