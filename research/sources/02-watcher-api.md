# Source 02 — Watcher API

- Captured: 2026-12-03
- URL: https://crustdata.com/apis/watcher
- URL: https://crustdata.com/llms.txt

## What Watcher does

- Watch up to 10,000 people or companies per watch, or save a search and
  get new matches
- Trackable fields: 500+ company, 200+ person
- Check cadence: hourly, daily, weekly, monthly
- Delivery: webhook, Slack, email
- Includes before/after values per changed field
- Supports mixed cross-dataset filters (company+people+jobs in one watch)

## Pricing

- **"Pay only when a watch finds something"**
- **"A run that finds no change costs nothing, and checking more often
  doesn't change the price"**
- Credits per record found:
  - Person Discovery / Job / Company Discovery / Social Post: 0.5–150
  - Person List / Company List: 5–150
- Top of range = freshest (1-day refresh or live web search on every run)

## Competitive position (per Crustdata)

| Feature           | Crustdata                   | Coresignal | PDL | ZoomInfo        |
| ----------------- | --------------------------- | ---------- | --- | --------------- |
| Webhook support   | Any tracked field           | Job changes only | No  | Enterprise only |
| Realtime updates  | Checks hourly               | Weekly     | N/A | Unspecified     |

## Implications for the Freshness Lab hypothesis

- **Direct answer to "Does Crustdata already do this?":** Yes. Watcher is
  a full change-detection product, priced on the find side.
- The Freshness Lab's original premise — smart caching to reduce
  wasted re-fetches from a provider — is a **customer-side problem that
  Crustdata has already removed** from the customer side via webhooks.
- But the economics flip inside Crustdata: because empty polls are free
  to the customer, Crustdata itself pays for every "check that found
  nothing." Minimizing empty polls while meeting the SLA is a real
  research question — **for Crustdata internally**, not for their
  customers.

## Open hypothesis to test

**H1 (internal-polling cost model):** Can an adaptive polling strategy
(e.g., per-entity change-rate estimation, hazard-model-driven scheduling)
reduce Crustdata's backend fetches at a fixed freshness SLA, compared to
their current cadence tiers (hourly/daily/weekly/monthly)?

This needs more evidence before it becomes a candidate:
- What does Crustdata's own cadence model actually do today? (Unknown)
- Is their current approach already adaptive? (Unknown — check docs/blog)
- Do their customers ever complain about staleness at the higher tiers?
  (Unknown — check community/forums/GitHub issues)
- Would they share any cost data, even order-of-magnitude? (Unknown)

## Next

Open docs.crustdata.com for API-level freshness/caching behavior, then
pricing page, blog (engineering posts), and GitHub (open-source repos).
