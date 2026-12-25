---
id: bawan.market-data.price-history-store.to-date
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Normalize a DataFrame timestamp to a date
sources:
  - path: bawan-mcp/bawan/market_data/price_history_store.py
    startLine: 68
    endLine: 71
    digest: sha256:6dde9ce62eae7ea6a1909e42200aebe8ab9ce7d3f28ff8914bc1847adabb858a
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

Normalizes a DataFrame index entry to a tz-naive date, dropping timezone information when present.