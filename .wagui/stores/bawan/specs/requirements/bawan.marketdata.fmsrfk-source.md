---
id: bawan.marketdata.fmsrfk-source
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch monthly trading for a stock's year
sources:
  - path: bawan-mcp/bawan/sources/twse/fmsrfk.py
    startLine: 48
    endLine: 84
    digest: sha256:687e9d541db81d2b62ef826d4e139e11c98f6fddeb9bd9904f29297652ff521e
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

WHEN a caller requests a security code's monthly trading for the year of a date (YYYYMMDD; empty for this year), THE MONTHLY-TRADING SOURCE SHALL fetch the FMSRFK report and return each month's high, low, weighted average price, transactions, value, volume and turnover rate as a MonthlyTradingYear, or None when TWSE has no record (unlisted code). It raises UpstreamFormatError when the reply is malformed.

Derives from twsemcp.sources.twse.fmsrfk.monthly-trading