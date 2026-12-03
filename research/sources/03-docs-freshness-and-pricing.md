# Source 03 — Docs: data updates and pricing

- Captured: 2026-12-03
- URLs:
  - https://docs.crustdata.com/general/capabilities
  - https://docs.crustdata.com/general/data-updates
  - https://docs.crustdata.com/general/pricing

## Freshness model

- Indexed person/company/job/technographics: refreshed every **1 to 30 days**
- Social posts: every 1 to 45 days
- "Most active profiles" refreshed as often as daily (→ they already run
  an **internal adaptive refresh policy** we don't yet understand)
- Every record carries `updated_at` — staleness is explicitly exposed
- Job postings carry both `date_added` and `date_updated`
- Live endpoints retrieve from the web at request time (enterprise/add-on)
- `verified: true` on contact enrich triggers a request-time re-check

## Watcher SLA tiers (person entity watcher)

| SLA (days) | Credits per changed entity |
| ---------- | --------------------------- |
| 30 (default) | 5 |
| 14 | 10 |
| 7 | 20 |
| 3 | 50 |
| 1 | 150 |

Company entity watchers: 30-day only (5 credits).
Discovery watchers (person/company/job/social post): 30-day default
(0.5–2 credits per match) vs 1-day (150).

**Cost ratio 1-day vs 30-day = 30×.**

## Enrich pricing

- `/person/enrich` indexed: 1 (base) → 14 (max, all add-ons)
- `/person/professional_network/enrich/live`: 7 per profile
- `/company/enrich` indexed: 2 (base) → 9 (max)
- `/company/professional_network/search/live`: 2 per company
- `/web/search/live`: 1 per started 10 results
- `/person/contact/enrich` verified add-on: +0.5 per verified email

**Live vs cached price multiplier for person enrich = 7×.**

## Billing surface for cost modelling

- `X-Credits-Used` header on every response (actual cost of a call)
- `GET /account/endpoints` returns the account's own prices for every
  endpoint, including `watch_rates` by dataset/kind/freshness — free call
  → a cost estimator can read it directly without scraping
- "Charged only for what's delivered on recurring runs" — Crustdata
  absorbs the cost of empty polls and of over-eager cadences

## Sharpened opportunity: Watcher-SLA tuning

Given the 30× spread between the 30-day and 1-day SLA, and `updated_at`
exposed per record, a customer running a 10,000-person watch at the 1-day
SLA pays **1,500,000 credits per full-refresh cycle** vs. **50,000** at
30-day. If only ~5% of those people change meaningfully per month, the
customer wastes 28/30 of their premium at 1-day. A tool that:

1. Reads a customer's watch history and their records' `updated_at`
   distribution,
2. Estimates per-entity (or per-cohort) change rate,
3. Recommends an SLA tier per entity, or suggests splitting one watch
   into cohorts at different tiers,

would quantifiably reduce spend while keeping an explicit freshness SLA.

**This is a different product from the original Freshness Lab** (which
was a generic-cache simulator). It is anchored in Crustdata's actual
pricing structure, its `updated_at` field, and its public `watch_rates`
endpoint.

## Still unknown (needs more research before this becomes a candidate)

- Do real customers actually pick suboptimal SLA tiers? → look for
  support threads, community posts, case studies, GitHub discussions
- Is there any Crustdata-published guidance on choosing SLA tiers?
- Does Crustdata ship any cost-aware tooling already (dashboard "right
  size this watch", ML-tuned tier)? → changelog
- Would Crustdata, which loses revenue if customers downsize tiers, be
  the right audience, or is the audience a cost-sensitive Crustdata
  customer?
- What does Crustdata's own internal adaptive refresh use?

## Next

- Changelog (what are they shipping right now?)
- Blog (engineering posts)
- GitHub (open-source repos; Company Researcher is open source)
- A real case study for a customer running Watcher at scale
