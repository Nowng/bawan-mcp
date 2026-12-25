---
id: bawan.research.providers.finmind.map-items
type: impl-note
ears: null
status: confirmed
nature: presentation
origin: explicit
confidence: 0.9
title: Map FinMind items to shared shape
sources:
  - path: bawan-mcp/bawan/research/providers/finmind.py
    startLine: 207
    endLine: 238
    digest: sha256:94fe04125e3dbf4aac12ca696ebec4462fb688f6a5cc895a12827b08e8f3c69c
    certainty: static
edges: []
review:
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
---

Maps raw FinMind news items to the shared 11-key provider shape — url, title, content truncated to 2000 chars (also raw_content), published_date, default score 0.7, financial_relevance, provider 'finmind', author, domain, and is_authoritative — skipping non-dict items.