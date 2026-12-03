# Source 01 — crustdata.com homepage

- Captured: 2026-12-03
- URL: https://crustdata.com
- Method: mcp__Claude_Browser__get_page_text

## Positioning

- Tagline: "Real-Time B2B Data Provider for AI Agents"
- Explicit target: AI agents
- Scale: 1B+ profiles, 60M+ companies
- Stated differentiators: freshness, entity matching across sources,
  semantic search

## Product surface (from footer)

- Company Enrichment API
- Company Search API
- People Enrichment API
- People Search API
- Jobs API
- Posts API
- **Watcher API** ← change detection, signals
- Company Dataset
- People Dataset
- MCP server (`https://install.crustdata.com/mcp`)
- `llms.txt` is linked in the footer

## Use cases they list (10 on homepage)

1. Data in your product — "live company data feature"
2. Talent matching — "99% candidate coverage"
3. Call prep — "every attendee researched before the call"
4. Research agents — "agents pull live company and people data mid-task"
5. Candidate search — "from 15 to 40+ filters per candidate"
6. CRM signals — "job changes, hiring and funding signals pushed into every account"
7. Signup enrichment — "every signup enriched the second it arrives"
8. Trial scoring — "scores every trial account"
9. Portfolio alerts — "alerts the moment a portfolio founder or exec moves"
10. Faster sourcing — "full day → 2.5 hours"

## Competitors they position against

Coresignal, PeopleDataLabs, MixRank, Proxycurl, Clay, Clado, Bright Data,
Clearbit, Scrapin.io, ZoomInfo, Enrich Layer, SerpApi.

## Implications for the Freshness Lab hypothesis

- **Freshness is already a stated value prop**, not a gap. They say "we
  index the entire web ... and keep it fresh."
- **Watcher API exists for change detection**. Cases 6 and 9 above (CRM
  signals, portfolio alerts) are already productized.
- The Freshness Lab was going to simulate a cache around a slow provider.
  Crustdata's model is the opposite: they *are* the provider, and they
  push changes out. That's a different architectural position.

## Next

Open `/docs`, Watcher API page, `llms.txt`, and the blog to see what
Crustdata already covers in detail before deciding if there's any gap.
