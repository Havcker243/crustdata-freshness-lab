# Person-profile freshness benchmark

Measures how fast each major B2B data provider reflects a verifiable
real-world person-record change (role start, role end, title change,
employer change) in its returned record.

Modelled on the plug-in pattern of
[crustdata/benchmarks](https://github.com/crustdata/benchmarks), so a
mature version of this track can be contributed upstream.

## What it measures

For each tuple `(provider, person, event)` where `event` is a
real-world transition at a known `event_date`:

- `observed_date` — the earliest run in which the provider's returned
  record reflects the post-event state (new role, new title, new
  employer, or role end).
- `lag_days = observed_date - event_date`

Reported per provider across the panel:

| Metric | Definition |
| --- | --- |
| `reflected_within_7d` | share of events reflected ≤ 7 days after the event |
| `reflected_within_30d` | share reflected ≤ 30 days after |
| `reflected_within_90d` | share reflected ≤ 90 days after |
| `lag_p50_days` | median lag over reflected events |
| `lag_p90_days` | 90th-percentile lag |
| `matched_rate` | share of panel the provider returned any record for |
| `cost_per_person` | mean credits / dollars per recorded enrich call |

A provider that never reflects the event within the observation window
is counted as unreflected, not infinity.

## Why these metrics

- **"Reflected within N days"** is the number a buyer cares about:
  "will my product see this change within my SLA?"
- **Median and p90 lag** captures the shape of the tail — a provider
  with a good median but a long tail is risky for signal-based
  workflows.
- **Matched rate** separates freshness from coverage. A provider that
  always returns fresh data on 20% of the panel is not a freshness
  winner.

## Ground-truth sources (phased)

### Phase 1 — YC batch rosters (starter)

Why: public, dated, fully reproducible. YC publishes each batch's
founders with a join date. A founder in batch W24 started a verifiable
role at a verifiable company on a verifiable date.

Source: the batch pages on `startupschool.org` and `ycdb.co`. Pulled
by `src/ground_truth/yc.py` into a normalized schema.

### Phase 2 — SEC Form 4 / 8-K officer changes

Why: machine-readable, legally reliable, broader than YC. Covers
listed companies only.

### Phase 3 — GitHub-verified moves

Why: fully public, email-anchored for engineers; narrow slice but
unambiguous. Last to add because the signal is noisy.

## Ground-truth schema

`data/ground_truth/<source>/events.jsonl` with one record per line:

```json
{
  "event_id": "yc-w24-founder-123",
  "source": "yc_batch_roster",
  "source_version": "2026-12-03",
  "person": {
    "name": "Alice Example",
    "linkedin_url": "https://www.linkedin.com/in/aliceexample",
    "email": null,
    "github_username": null
  },
  "event": {
    "type": "role_start",
    "event_date": "2024-01-15",
    "to_company": {
      "name": "Example AI",
      "domain": "example.ai",
      "crustdata_company_id": null
    },
    "to_title": "Founder",
    "from_company": null
  },
  "evidence_urls": [
    "https://www.ycombinator.com/companies/example-ai"
  ]
}
```

- `event_date` is the published start date, not the day we collected it.
- `evidence_urls` points at the public record that establishes the
  event. The scoring run reads these only when a provider disputes the
  event and a manual audit is needed; it does not fetch them in the
  loop.
- `source_version` is the date the roster snapshot was taken. The
  roster at YC's URL is live; the version pins the snapshot we used.

## Provider interface

Each provider lives under `src/providers/<name>.py` and exports:

```python
def fetch(person: dict, run_date: str) -> dict:
    """Return the raw envelope from the provider for this person."""
def parse(envelope: dict) -> dict:
    """Normalize to the common PersonRecord shape (see SCHEMA.md)."""
```

A run calls `fetch` once per (person, run_date) and caches the raw
response under `data/raw/<provider>/<run_date>/<person_id>.json`. Score
and report both read only from the cached responses, so re-runs cost
no credits.

See `SCHEMA.md` for the normalized `PersonRecord` shape.

## Runs

A **run** fetches each person in the panel once from each configured
provider and records the response. The benchmark compares runs over
time against the ground-truth events to compute lag.

For a cold start we need at least two runs: one close to the event
and one some time after, so that the benchmark can observe whether
the provider's record changed. For the pilot, we plan one run per
week for four weeks.

## Scoring

`src/score.py` reads `data/raw/<provider>/<run_date>/*.json` and the
ground-truth events, then emits
`data/scored/<run_date>/<provider>.json` with the metrics defined
above. `src/report.py` prints the comparison table and a per-provider
lag distribution.

From the benchmark directory, run
`python -m src.history --provider mock --through 2026-02-25` to score across
saved runs. This reports the first matching snapshot for each event, the
last prior post-event snapshot without a match, and any early matches.
Missing files are treated as unobserved. The committed mock data reports
7 days of first-observed lag for all three events, even with the later
February snapshot included.

## Reproducibility

- All fetched data is committed under `data/raw/` to let anyone re-run
  scoring without API keys.
- Ground-truth snapshots are pinned by `source_version`.
- Each provider's `fetch` result includes `meta.latency_ms` and
  `meta.response_received_at` so scoring is independent of when it
  runs.

## Non-goals

- We do not measure *accuracy* of the data beyond the event's own
  fields. People-search accuracy is already covered by
  `crustdata/benchmarks`.
- We do not try to attribute _why_ a provider's record is stale.
  "Lag happened" is the measurement.
- We do not fetch LinkedIn or any other source outside each provider's
  API.
