---
id: bawan.market-data.price-history-store.cached-date-range
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Return the cached date span for a symbol
sources:
  - path: bawan-mcp/bawan/market_data/price_history_store.py
    startLine: 240
    endLine: 254
    digest: sha256:cab6c02a56ef4ae6e5b9d572761b6072308f3c08f396268ea28ba698803826a2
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

WHEN the cached coverage is queried for a symbol, THE PRICE HISTORY STORE SHALL return the minimum and maximum cached dates as a tuple, or None when the symbol or its price bars do not exist.