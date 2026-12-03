# Crustdata Research

Evidence-gathering pass before committing to any product direction.

## Standard

Every candidate problem area must answer these six questions with evidence
(not assumptions). Questions left as "unknown" are permitted, but they must
be marked as such — never silently filled in.

| Question                        | Evidence required                              |
| ------------------------------- | ---------------------------------------------- |
| Does Crustdata already do this? | Official documentation or product behavior     |
| Who would benefit?              | Real customer workflow or documented use case  |
| What problem are we solving?    | Observed limitation or testable hypothesis     |
| Why is our approach better?     | Comparison with an existing baseline           |
| Does it actually work?          | Reproducible tests and benchmarks              |
| Would Crustdata find it useful? | Measurable value, ideally validated by team    |

## Hypothesis under test

**Freshness Lab** (scaffolded earlier in `src/freshness_lab/`) assumes cache
freshness is a real pain point for Crustdata customers. Under this standard
it is an unvalidated hypothesis, parked until evidence justifies it.

## Layout

- `sources/` — raw captures from docs, blog, GitHub, forums, HN, Reddit
- `candidates.md` — matrix of problem areas with the six-question answers
- `recommendation.md` — strongest candidate, or justified pivot

## Rule

Negative results are valid outcomes. If Crustdata already solves the
Freshness Lab's hypothesis well, we pivot rather than build it anyway.
