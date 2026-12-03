# Schemas

## Ground-truth event

`data/ground_truth/<source>/events.jsonl`, one JSON object per line.

| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| `event_id` | string | yes | Unique, stable across runs |
| `source` | string | yes | e.g. `yc_batch_roster`, `sec_form_4`, `github_employer_change` |
| `source_version` | ISO-8601 date | yes | Snapshot date of the roster/source |
| `person.name` | string | yes | |
| `person.linkedin_url` | string \| null | yes | Preferred identifier for provider lookup |
| `person.email` | string \| null | no | Only if the public source gave it |
| `person.github_username` | string \| null | no | Only for the GitHub source |
| `event.type` | enum | yes | `role_start`, `role_end`, `title_change`, `employer_change` |
| `event.event_date` | ISO-8601 date | yes | The published event date, not the day we collected |
| `event.to_company.name` | string | when type ≠ `role_end` | |
| `event.to_company.domain` | string \| null | no | Preferred identifier for provider lookup |
| `event.to_title` | string \| null | no | |
| `event.from_company.name` | string \| null | no | |
| `event.from_company.domain` | string \| null | no | |
| `evidence_urls` | string[] | yes | At least one public URL that supports the event |

Values are not inferred. If a source does not give a field, it is
`null`, not guessed.

## Normalized `PersonRecord` from a provider

Returned by every provider's `parse`. This is what the scorer reads.

```json
{
  "provider": "crustdata",
  "fetched_at": "2026-12-03T07:30:00Z",
  "matched": true,
  "match_status": "matched",
  "current": {
    "title": "Founder",
    "company_name": "Example AI",
    "company_domain": "example.ai",
    "start_date": "2024-01-15",
    "end_date": null
  },
  "past": [
    { "title": "Senior Engineer", "company_name": "Bigco",
      "company_domain": "bigco.com",
      "start_date": "2020-06-01", "end_date": "2023-12-15" }
  ],
  "updated_at": "2026-11-28T00:00:00Z",
  "cost": { "unit": "credits", "amount": 1.0 },
  "meta": { "latency_ms": 420, "response_received_at": "2026-12-03T07:30:00.420Z" }
}
```

Rules every provider's `parse` must follow:

- `current` is the most recent role known to the provider; `null` if
  no current role is present.
- `start_date` and `end_date` use ISO dates; a provider that reports
  only months fills day = 01 and records that fact in `meta.notes`.
- `updated_at` is the provider's own staleness timestamp when present;
  `null` for providers that don't expose it.
- `match_status` carries the provider's own value when documented
  (Crustdata's `matched` / `not_found` / `redacted`); otherwise
  derived from presence of a result.
- `cost.unit` is `credits` or `usd`. `credits` means the provider's
  own credit unit; the report page documents the conversion.
- `meta.latency_ms` is the wall time of the fetch, measured locally.
  `response_received_at` is a scorer-internal timestamp, not part of
  what the provider returned.

## Scored output

`data/scored/<run_date>/<provider>.json`:

```json
{
  "provider": "crustdata",
  "run_date": "2026-12-10",
  "panel_size": 100,
  "matched": 96,
  "reflected_within_7d": 0.64,
  "reflected_within_30d": 0.82,
  "reflected_within_90d": 0.91,
  "lag_p50_days": 5,
  "lag_p90_days": 42,
  "cost_total": 96.0,
  "cost_unit": "credits",
  "per_event": [
    { "event_id": "yc-w24-founder-123",
      "matched": true, "reflected": true, "reflected_at": "2026-12-10",
      "lag_days": 7 }
  ]
}
```

`per_event` is included for auditability, not display. The report
page reads only the aggregates.
