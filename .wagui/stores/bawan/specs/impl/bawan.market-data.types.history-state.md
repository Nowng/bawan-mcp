---
id: bawan.market-data.types.history-state
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Frozen price-history state snapshot type
sources:
  - path: bawan-mcp/bawan/market_data/types.py
    startLine: 22
    endLine: 25
    digest: sha256:22b9ab2c726851ec18211e05b9c91b76eaf7425221d5d7380128f473ed492f22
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

Frozen dataclass snapshot of a stock's price-history state: stock id, last refresh timestamp, and the tuple of covered dates.