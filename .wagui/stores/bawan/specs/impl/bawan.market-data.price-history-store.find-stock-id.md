---
id: bawan.market-data.price-history-store.find-stock-id
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Find a stock id by symbol
sources:
  - path: bawan-mcp/bawan/market_data/price_history_store.py
    startLine: 82
    endLine: 85
    digest: sha256:c3c28912a418e9e0224d8eac34e35aeb175eb03773b7d366a1b9c5f20b55b421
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

Returns the md_stocks id for the given symbol, or None when no row matches.