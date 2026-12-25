---
id: bawan.market-data.trading-calendar.is-closure
type: impl-note
ears: null
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Classify a holidaySchedule row as closure
sources:
  - path: bawan-mcp/bawan/market_data/trading_calendar.py
    startLine: 52
    endLine: 60
    digest: sha256:bc9e445048c95ff42f451d5d842ca1d42033ca67f79ce758e067f0be1c5e377f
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

Marks a TWSE holidaySchedule row a closure when its Name contains 無交易 or 休市 or its Description contains 放假 or 補假, unless the Name contains 開始交易 or 最後交易 (informational trading days, e.g. 農曆春節前最後交易日).