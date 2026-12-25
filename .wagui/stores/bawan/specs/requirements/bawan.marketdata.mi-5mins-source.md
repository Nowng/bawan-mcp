---
id: bawan.marketdata.mi-5mins-source
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch monthly TAIEX OHLC history
sources:
  - path: bawan-mcp/bawan/sources/twse/mi_5mins_hist.py
    startLine: 45
    endLine: 77
    digest: sha256:fee49c5f3f2f152a79439446c5a1ab4e0c58dba009cc9c56114d8ac286b707c5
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

WHEN a caller requests TAIEX history for the month of a date (YYYYMMDD; empty for this month), THE TAIEX-HISTORY SOURCE SHALL fetch the MI_5MINS_HIST report and return every trading day's open, high, low and close index as an IndexMonth, or None when TWSE answers with anything but OK. It raises UpstreamFormatError when the reply is malformed.

Derives from twsemcp.sources.twse.mi-5mins-hist.taiex-history