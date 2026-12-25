---
id: bawan.market-data.types.company-info
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Company identity payload model
sources:
  - path: bawan-mcp/bawan/market_data/types.py
    startLine: 45
    endLine: 50
    digest: sha256:5b8ab20c9131c84b922ba208a49bca0abe1db449d1a01315a59daa9e0915b4ba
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

Pydantic model of optional company identity fields: name, sector, industry, website, and description.