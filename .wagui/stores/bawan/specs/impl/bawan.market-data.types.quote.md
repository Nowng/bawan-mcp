---
id: bawan.market-data.types.quote
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Stock quote payload model
sources:
  - path: bawan-mcp/bawan/market_data/types.py
    startLine: 36
    endLine: 42
    digest: sha256:e85f9d8ab218a8fc41e04baf322fde74c29eb39e1ac995460a8a9deea9636cb2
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

Pydantic model for a stock quote payload: symbol, price, change, change percent, volume, and timestamp.