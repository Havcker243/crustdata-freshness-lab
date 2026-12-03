# Source 07 — Customer voice (Reddit and GitHub via Google)

- Captured: 2026-12-03
- Method: Google search for "crustdata" + limitation/bug/wish-it on
  reddit.com, github.com, news.ycombinator.com
- Reddit itself is blocked in our browser, so only search-result snippets
  were captured, not the full threads. Threads should be re-read manually
  before any claim is published.

## Relevant snippets

- **r/SaasDevelopers (≈6 months ago)**: "We recently tried Crustdata
  that market themselves as a real-time data provider but after digging
  in, we found their flat files are only updated..."
- **r/gtmengineering (≈7 months ago)**: "Crustdata - pulls data in
  realtime so current role accuracy is better. ... Main limitation is
  they update monthly not realtime, so you're..."
- **r/SalesOperations (≈1 month ago)**: "Crustdata - job change
  webhooks so the move gets pushed to you ... List first enrichment
  doesn't work for signal first use cases."
- **r/AI_Agents (≈2 months ago)**: "Crustdata has agent rate limits,
  realtime data and full fields per record. PDL has generous limits
  and is bulk friendly, it just refreshes ..."
- **r/B2BSaaS (≈7 months ago)**: "Crustdata was our next move and
  honestly we thought we'd solved it ..."

## GitHub issue (public repo not owned by Crustdata)

- **rocketride-server#2335**: "Crustdata tool schemas omit person filter
  groups and discard field projections" — labeled as a bug. Tells us
  one real integration quirk users have run into.

## What customers consistently say

- Crustdata is better than peers on current-role / real-time accuracy.
- The "real-time" claim is uneven — the indexed/bulk files refresh on
  a 1-to-30-day cadence, which several customers only discovered after
  signing up.
- Watcher / webhook flows for job-change signals are a differentiator.

## Implication

There is a measurable gap between the **marketed** "real-time" claim
and the **actual** per-record staleness distribution. Customers discover
this only after onboarding. An honest, public, third-party-replicable
measurement of this gap — per-field, per-dataset, per-provider — would
address a real buying-time pain. This is the clearest "freshness"
opportunity I have seen in the research.
