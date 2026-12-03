# Source 05 — Appsmith case study + open-source benchmarks

- Captured: 2026-12-03
- URLs:
  - https://crustdata.com/casestudies/appsmith-live-company-people-data
  - https://github.com/crustdata/benchmarks

## Appsmith case study — direct quotes about freshness

- "We needed an API that would work at our velocity and it would have
  fresh data. That was really important for us because we were dealing
  with social media pages and data from social media. And for that, we
  only found one player." — Abhishek Nayak, CEO, Appsmith
- "Social Data Freshness Was a Hard Product Requirement"
- "Users expect their generated websites to reflect their current role,
  current company, and current professional context, not a cached record
  from weeks or months ago"
- "Across the four providers Appsmith evaluated, including ZoomInfo,
  Apollo, and Clay, only one could deliver the freshness their product
  demanded."

**Implication:** freshness is a real customer-side pain and a real
buying criterion, not vendor marketing. Appsmith evaluated four vendors
before finding one that cleared the bar. There is a buyer-evaluation
problem: _how do you measure freshness honestly_?

## crustdata/benchmarks (public GitHub)

Two benchmark tracks already published:

1. **People Semantic Search Benchmark** — 100 queries, scored against
   natural-language retrieval tasks. Crustdata #1 on strict-pass 95.5%,
   R@1 95.0%, R@10 100.0%.
2. **Technographics Benchmark** — 1,004 companies, cross-provider
   consensus as ground truth (2-of-5), F1/recall/precision per category.
   Has an **All-time** track and a **Fresh** track (techs seen in last
   12 months). Crustdata #1 on both.

Both repos are:
- MIT-licensed
- Python, stdlib only (no third-party deps for the main runner)
- Plug-in architecture — contributors can add their own provider as a
  module under `src/searchers/` or `src/providers/` with `fetch` and
  `parse` functions.
- Cache responses under `data/raw/` so re-runs are free.

**This is the paradigm Crustdata uses for externally validating their
accuracy.** Any benchmark we build should fit this pattern.

## What's NOT in crustdata/benchmarks yet

- **No person-profile freshness benchmark.** The fresh track only
  exists for technographics. For the pain point the Appsmith case study
  describes (job changes, role changes on social profiles), there is no
  public measurement.
- No "staleness" or "latency to reflect change" metric for any dataset.
- No comparison across all providers on the same person panel.

## Implications for our direction

Crustdata already runs two benchmarks and has a clean, contributable
pattern for new ones. The most natural, provably useful contribution
with public ground truth would be a **person-profile freshness benchmark**:
sample N recent, verifiable job changes from a public source; measure
lag per provider; add it to crustdata/benchmarks as a third track.
