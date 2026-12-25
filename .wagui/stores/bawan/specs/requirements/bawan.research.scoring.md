---
id: bawan.research.scoring
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Research Scoring
sources:
  - path: bawan-mcp/bawan/research/providers/scoring.py
    startLine: 105
    endLine: 156
    digest: sha256:2dc2021b6ab8cadaa407aee7068e25074bc3bf5183d5d914798ab305fd2f054e
    certainty: static
  - path: bawan-mcp/bawan/research/providers/scoring.py
    startLine: 100
    endLine: 102
    digest: sha256:27ea50ab00218300a42a9f77eb800384f58e8f777ef2749a090ec8080bdf7385
    certainty: static
edges: []
review:
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
---

WHEN scoring a result's financial relevance, THE SCORING LAYER SHALL add a domain-tier bonus (0.4 top-tier, 0.3 high-quality, 0.2 other financial domains), capped keyword-density credit (0.05 per match, max 0.3), a 0.1 title bonus for financial terms, and a recency bonus (0.1 within 30 days, 0.05 within 90), clamped to 1.0; unparseable dates are ignored; WHEN checking a URL, THE SCORING LAYER SHALL report whether its domain is one of the authoritative financial sources (SEC/EDGAR, Federal Reserve, Treasury, Bloomberg, Reuters, WSJ, FT).

Derives from maverick.research.providers.scoring.financial-relevance, maverick.research.providers.scoring.is-authoritative-source