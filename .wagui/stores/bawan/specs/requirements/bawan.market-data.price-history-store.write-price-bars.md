---
id: bawan.market-data.price-history-store.write-price-bars
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Upsert price bars and count supplied dates
sources:
  - path: bawan-mcp/bawan/market_data/price_history_store.py
    startLine: 158
    endLine: 189
    digest: sha256:01883e79245fa5f19fe406649a9e9b9aeceec3d9911ca4fddba1bed5ee5e3474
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

WHEN price bars are upserted for a symbol, THE PRICE HISTORY STORE SHALL convert financial values through Decimal rather than float arithmetic, keep the last supplied bar for duplicate dates, reject backends other than SQLite or PostgreSQL, and return the number of distinct supplied dates.