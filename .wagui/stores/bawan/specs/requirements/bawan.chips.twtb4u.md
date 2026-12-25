---
id: bawan.chips.twtb4u
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch day-trading list and totals
sources:
  - path: bawan-mcp/bawan/sources/twse/twtb4u.py
    startLine: 80
    endLine: 126
    digest: sha256:8b28d4aaec8fc03b057c91da4ed6824f57b09aae9b31c6f86aef0acb33c475fd
    certainty: static
edges: []
review:
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN a caller requests the day-trading list for a date (YYYYMMDD; empty for the latest trading day), THE DAY-TRADING SOURCE SHALL fetch TWTB4U and return the market summary plus each eligible security's day-trading volume and values — or the list alone with unpublished figures when TWSE has not yet published the day's numbers — or None when TWSE has none. It raises UpstreamFormatError when the tables' fields changed.

Derives from twsemcp.sources.twse.twtb4u.day-trading