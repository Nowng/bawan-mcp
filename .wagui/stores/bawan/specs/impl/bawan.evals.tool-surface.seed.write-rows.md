---
id: bawan.evals.tool-surface.seed.write-rows
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Write fixture rows for positions and symbols
sources:
  - path: bawan-mcp/bawan/evals/tool_surface/seed.py
    startLine: 89
    endLine: 107
    digest: sha256:f103981858e037d4db809b58f32a0d2b0cc80e43520ec612072b4fe3b93b50ec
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

For a seeded fixture database, writes the five synthetic portfolio positions through the portfolio data layer and ledger and registers the nine screening symbols in the market-data store, with no network access and no price bars.