---
id: bawan.market-data.trading-calendar.trading-days
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Resolve trading days via calendar seam
sources:
  - path: bawan-mcp/bawan/market_data/trading_calendar.py
    startLine: 79
    endLine: 92
    digest: sha256:91b3e25b73cb307964a615e7625fc4b5bce52be8a829e907178cc87589058275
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

Resolves exchange trading days in [start, end] through a calendar that either exposes schedule(start_date, end_date) or is a plain callable, returning the sorted, de-duplicated list of tz-naive dates.