---
id: bawan.market-data.price-history-store.empty-price-frame
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Build an empty price-bar frame
sources:
  - path: bawan-mcp/bawan/market_data/price_history_store.py
    startLine: 74
    endLine: 79
    digest: sha256:547b7a95f973fa4a8d494c8df8fd2a009d6dabb8f20288913605a2451fca2faf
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

Returns an empty DataFrame with a nanosecond-resolution DatetimeIndex named Date and one column per price column, int64 for Volume and float64 otherwise.