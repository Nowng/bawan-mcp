---
id: bawan.market-data.services.price-history.read-range
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Read cached bars for a date range
sources:
  - path: bawan-mcp/bawan/market_data/services/price_history.py
    startLine: 110
    endLine: 112
    digest: sha256:2076ae198d9d6dfec6cb4740ef31f147d8d86cc42218d4777d60b8bf302a6892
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

Reads the cached price bars for a symbol between two dates in a read-only session and returns them as a DataFrame.