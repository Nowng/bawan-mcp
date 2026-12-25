---
id: bawan.market-data.price-history-store.commit-history-snapshot
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Commit a snapshot only at the latest generation
sources:
  - path: bawan-mcp/bawan/market_data/price_history_store.py
    startLine: 220
    endLine: 237
    digest: sha256:7e421e815601bacdbdea767aaaeeb0b5966e380519f8b2f5bc0e9b8708beff04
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

WHEN a snapshot commit is attempted, THE PRICE HISTORY STORE SHALL accept it only while the stock's stored generation still equals the reserved one, atomically stamping the refresh time and writing the entire bar frame in the same transaction; a superseded generation is rejected with False and writes nothing.