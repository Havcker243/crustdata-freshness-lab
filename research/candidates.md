# Candidate Problem Areas

All six evidence columns are backed by a source in `sources/`, or
explicitly marked `unknown`.

## Candidates

### A — Watcher-SLA cost optimizer

A tool that reads a customer's Watcher config, the `updated_at` history
of their tracked entities, and `/account/endpoints`'s watch_rates, then
recommends a per-cohort SLA tier (1/3/7/14/30-day) that minimizes credit
spend at a declared freshness target.

| Question | Evidence | Verdict |
| --- | --- | --- |
| Does Crustdata already do this? | No in-product SLA-tuning tool. Customers pick a tier manually when building a watch. [sources/03] | Gap |
| Who would benefit? | Customers running entity-list watchers on large rosters (recruiting, executive-search, CS champions, VC portfolios). [sources/02, sources/05] | Clear |
| Problem | SLA cost spread is 30× between 30-day (5c) and 1-day (150c). A 10,000-person list at 1-day costs 1.5M credits per refresh cycle; at 30-day, 50K. Customers over-buy freshness. [sources/03] | Clear |
| Why ours is better | Baseline is "pick one tier for the whole watch". Our tool recommends per-cohort tiers from observed change rate. No baseline tool exists on the market. [sources/03, sources/06] | Likely |
| Does it work? | Not built. Measurable by replaying a watch's history under alternative tier mixes and computing savings at the same alert recall. | Need to prove |
| Would Crustdata care? | Ambiguous. Short-term revenue loss (customers downsize tiers) vs. longer-term churn reduction and sharper pitch. Unverified. | Unknown |

### B — Person-profile freshness benchmark

A reproducible benchmark that measures lag between a verifiable
real-world change (job change, title change, role start) and when each
major data provider reflects it. Published as a third track in
`crustdata/benchmarks`, following the existing plug-in pattern.

| Question | Evidence | Verdict |
| --- | --- | --- |
| Does Crustdata already do this? | No. `crustdata/benchmarks` has a technographics "Fresh" track (12-month window) and a people-search accuracy track, but no person-profile staleness track. [sources/05] | Clear gap |
| Who would benefit? | Buyers evaluating providers; the Appsmith case study is the canonical example — they evaluated 4 providers to find one fresh enough. [sources/05] | Clear |
| Problem | Customers can't measure provider freshness honestly before buying. Marketing says "real-time", actual flat-file/indexed cadence is 1-30 days. Several customer complaints on r/SaasDevelopers, r/gtmengineering about discovering this after sign-up. [sources/07] | Clear |
| Why ours is better | No open-source person-freshness benchmark exists today. Baseline is each vendor's own marketing claims. Our contribution is reproducibility + public ground truth. [sources/05, sources/06] | Clear |
| Does it work? | Not built. Measurable: median lag in days per provider, per field. Reproducible: public ground-truth source (e.g., YC batch rosters, SEC Form 4 officer changes, GitHub-verified org moves), fetch script, scoring script, raw data in `data/raw/` as the repo already does. [sources/05] | Need to prove |
| Would Crustdata care? | Yes. They already publish benchmarks where they win on freshness; adding a track they'd also win on strengthens their public case. Natural PR path via `crustdata/benchmarks`. [sources/05] | Likely yes |

### C — Cost-aware Crustdata SDK wrapper

A thin Python/TS wrapper around the Crustdata API that reads
`X-Credits-Used`, pulls account prices from `/account/endpoints`,
caches by `updated_at` with configurable TTL, and surfaces cheaper
equivalent calls (drop unused premium groups, switch to batch, use
cached when staleness allows).

| Question | Evidence | Verdict |
| --- | --- | --- |
| Does Crustdata already do this? | Not that we've found. They ship client scaffolding (`skills`, `tools`, `vercel-crustdata-template`, `n8n-nodes-crustdata`, `openAPI-specifications`), none of which is a cost-aware wrapper. The Usage API exists but is read-only; no client SDK uses it. [sources/06, sources/04] | Likely gap |
| Who would benefit? | Any developer building sustained workloads against Crustdata. Agent operators (MCP use cases) especially, where wasted calls compound. [sources/01, sources/04] | Clear |
| Problem | Developers pay for premium groups and live endpoints without easy visibility into what each call costs until the monthly bill. 7× price multiplier (indexed vs live), 2×–47× multiplier for optional add-ons. [sources/03] | Clear |
| Why ours is better | No open-source cost-aware Crustdata wrapper exists. [sources/06] | Clear |
| Does it work? | Not built. Measurable: pre/post spend on a fixed workload, dev-time savings on API exploration. | Need to prove |
| Would Crustdata care? | Ambiguous, like candidate A. Likely a net positive if it increases adoption velocity (Appsmith half-day shipping story), negative if it just shaves revenue from existing customers. [sources/05] | Unknown |

## Items we considered and dropped

- **Original Freshness Lab (adaptive-cache simulation)** — answered
  negative under "Does Crustdata already do this?". Watcher API,
  `updated_at` exposure, and `verified: true` on contact enrich cover
  the customer-facing side; internal adaptive refresh ("most active
  profiles daily") covers the provider side. [sources/01, sources/02,
  sources/03]
- **Internal-polling cost model for Crustdata itself** — dropped. We
  would be competing against Crustdata's own ML team on a problem they
  have pricing-signal and query-signal datasets we don't. [sources/04]
- **Semantic-drift agent memory for MCP** — dropped. This is a
  Claude/agent-framework problem, not a Crustdata problem.

## Open hypotheses (still speculative)

- There is likely a smaller gap worth exploring in **Watcher cost
  modelling tooling that Crustdata itself might ship** (not that we
  would ship as a third party). Candidate A's dashboard view could
  live inside Crustdata's own product. Noting it for the recommendation.
