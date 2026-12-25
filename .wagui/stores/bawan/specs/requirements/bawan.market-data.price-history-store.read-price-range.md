---
id: bawan.market-data.price-history-store.read-price-range
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Read cached price bars for a date range
sources:
  - path: bawan-mcp/bawan/market_data/price_history_store.py
    startLine: 116
    endLine: 155
    digest: sha256:26e626b0ab178b1f2a29ac165fd4ce4714f7841602fe52bb35ff0c2a960bf2e7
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

WHEN a caller reads cached price bars for a symbol between inclusive start and end dates, THE PRICE HISTORY STORE SHALL return them ordered by date in a frame with a stable nanosecond Date index, or an empty frame when the symbol or matching rows are missing.