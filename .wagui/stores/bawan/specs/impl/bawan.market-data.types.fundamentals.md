---
id: bawan.market-data.types.fundamentals
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Fundamentals aggregate payload model
sources:
  - path: bawan-mcp/bawan/market_data/types.py
    startLine: 69
    endLine: 75
    digest: sha256:a61ed3d35e08909bbacbf153576c8eca6b9da7ca0363a2eee4b7b02fef8b2149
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

Pydantic aggregate payload combining company info, market numbers, valuation and financials dicts, and trading stats for one symbol.