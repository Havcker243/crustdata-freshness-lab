# Source 04 — Changelog (Aug–Nov 2026)

- Captured: 2026-12-03
- URL: https://docs.crustdata.com/openapi-specs/2025-11-01/changelog

## What they have shipped recently (direction of travel)

### November 2026
- **Idempotency-Key** on every batch submit — safe retries, no double
  billing on timeout. They are investing in cost-control and reliability
  for batch workloads.

### October 2026
- NAICS / SIC classification on company search
- Polygon geo filters
- Research profiles (academic authors)
- **Usage API** — `GET /account/usage/summary`, `events`, `events/{id}`,
  `errors`. Customers can now introspect credits by endpoint, product,
  component. Free to call. This is the surface a cost-aware client
  library would plug into.

### September 2026
- **Realtime discovery watches** — 1-day SLA via live web search on each
  run, 150 credits per new record. They've productized the top of the
  freshness ladder.
- Social post discovery watches
- **Per-key credit caps on batch jobs** — the submitter checks the job's
  estimated cost plus running-batch exposure for that key, refuses
  overspend with `402 credit_limit_exceeded`. Crustdata is building
  spend guardrails into the API itself.
- Company Search ranked retrieval (semantic)

### August 2026
- `match_status` on person lookups: `matched`, `not_found`, `redacted`.
  **`not_found` means the identifier is queued for enrichment** — so
  customer queries are a demand signal into Crustdata's own refresh
  pipeline.
- `assessment.authenticity.tier` (0–9) and verdict on Person Enrich — an
  ML-tuned trust score, surfaced in the response.
- Cross-dataset filters on discovery watches (mix company + person +
  job filters in one watch).

## Reading the direction

Three parallel investments:

1. **More data** — new classifications, new filters, new datasets.
2. **More freshness options** — realtime discovery watches, 1-day SLA.
3. **More customer introspection and cost control** — Usage API,
   Idempotency-Key, per-key credit caps, `X-Credits-Used` header.

Thread 3 is the one most relevant to any "Freshness Lab" descendant. It
says Crustdata already thinks about customer spend and has shipped the
primitives a cost-aware tool would need.

## What they have *not* shipped (visible surface only — unverified)

- No customer-facing tool that recommends a Watcher SLA tier
- No customer-facing tool that suggests cheaper equivalent calls (drop
  premium groups, switch to batch, etc.)
- No published open-source change-rate benchmark for B2B entities
  (unverified — look at GitHub next)
