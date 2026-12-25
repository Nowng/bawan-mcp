---
id: bawan.market-data.price-history-store.reserve-history-generation
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Reserve the next history generation
sources:
  - path: bawan-mcp/bawan/market_data/price_history_store.py
    startLine: 210
    endLine: 217
    digest: sha256:ccf2be1acc9416fc0b221ba7acd7f130cfa99d97bb086a7d27441f63970f0e77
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

WHEN a snapshot generation is reserved, THE PRICE HISTORY STORE SHALL coalesce-increment the stock's history_generation by one within the caller's transaction and return the new value.