---
id: bawan.marketdata.fmtqik-source
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch monthly market turnover and TAIEX close
sources:
  - path: bawan-mcp/bawan/sources/twse/fmtqik.py
    startLine: 46
    endLine: 79
    digest: sha256:cdfdb9ca5f8d84edd389b09bdd57e7e8c8ef5b78cd2bc1e91f1863c4efc65dc3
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

WHEN a caller requests market turnover for the month of a date (YYYYMMDD; empty for this month), THE MARKET-TURNOVER SOURCE SHALL fetch the FMTQIK report and return every trading day's volume, value, transactions, TAIEX close and signed change points as a MarketMonth, or None when TWSE answers with anything but OK. It raises UpstreamFormatError when the reply is malformed.

Derives from twsemcp.sources.twse.fmtqik.market-turnover