# Crustdata Freshness Lab

Research project: measure how fresh each major B2B data provider's
person records actually are, compared to verifiable real-world events
(a founder joining a YC batch, an officer named in an SEC 8-K, a
GitHub-verified employer change).

## Status (2026-12-03)

**Pivoted.** The project's first scaffold (a synthetic cache-refresh
simulator, in `src/freshness_lab/`) was built against an assumption
that research did not bear out. See `NOTICE.md` and
`research/recommendation.md` for the full argument.

The current direction is a **person-profile freshness benchmark**
under `benchmarks/person-freshness/`, modelled on the plug-in pattern
of [crustdata/benchmarks](https://github.com/crustdata/benchmarks),
so a mature version can be contributed upstream.

## Repository layout

```
research/              evidence-gathering pass behind the pivot
  sources/             one captured page per source
  candidates.md        three candidates with six-question matrix
  recommendation.md    why we chose Candidate B
benchmarks/
  person-freshness/    the current work
    README.md          methodology
    SCHEMA.md          ground-truth and provider record shapes
    src/
      ground_truth.py  load events from data/ground_truth/<source>/
      collect.py       fetch each person once per run_date
      score.py         compute per-run freshness metrics
      report.py        print the comparison table
      providers/
        base.py        PersonRecord + validation
        mock.py        deterministic mock for the dry run
        crustdata.py   stub against /person/enrich (not yet wired)
    data/
      ground_truth/    committed event rosters (JSONL per source)
      raw/             committed per-provider responses
      scored/          committed per-run metric files
    tests/             pytest suite for the end-to-end pipeline
NOTICE.md              why the Freshness Lab v0 scaffold is parked
src/freshness_lab/     parked v0 scaffold — reference only
scripts/check.ps1      runs the v0 scaffold's tests (parked, kept)
```

## Running the dry-run pipeline (no API key needed)

```powershell
cd benchmarks/person-freshness
python -m src.collect --provider mock --source yc_batch_roster --run-date 2026-01-27
python -m src.score   --provider mock --source yc_batch_roster --run-date 2026-01-27
python -m src.report  --run-date 2026-01-27
```

The fixture holds three mock YC founders with a `role_start` on
`2026-01-20`. The mock provider reflects the change 7 days after the
event, so a run on `2026-01-22` reports 0% reflection, a run on
`2026-01-27` reports 100% at `lag_p50 = 7`, and a run on `2026-02-25`
reports 100% at `lag_p50 = 36`.

## Running the tests

```powershell
cd benchmarks/person-freshness
python -m pytest tests/ -q
```

All tests use the committed fixture — nothing external.

## What's next

- Real YC batch-roster ingester (currently a 3-person fixture).
- Crustdata provider wired against `/person/enrich` and `X-Credits-Used`.
- Second provider (candidate: Coresignal or Proxycurl) for a real
  comparison.
- Across-runs lag analysis — today's scorer measures lag relative to
  the scoring run only; a second-stage reporter will compute the
  earliest run that reflected each event, which is the honest lag.
- Methodology notes before any public claims.

## The standard this project is held to

Every candidate and feature must answer six evidence questions
against cited sources before engineering starts, and negative results
are kept, not hidden. Full standard in
`research/candidates.md` and `research/recommendation.md`.
