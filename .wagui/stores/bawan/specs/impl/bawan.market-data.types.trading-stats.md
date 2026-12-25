---
id: bawan.market-data.types.trading-stats
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Trading statistics payload model
sources:
  - path: bawan-mcp/bawan/market_data/types.py
    startLine: 61
    endLine: 66
    digest: sha256:2f074c71ace33d8664226bf9aa8e9f8774ac30c32a376cc6dc143f59c1dc060b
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

Pydantic model of optional trading statistics: average volume, 10-day average volume, beta, and 52-week high/low.