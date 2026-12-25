---
id: bawan.marketdata.mops-monthly-revenue
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch a company's monthly revenue report
sources:
  - path: bawan-mcp/bawan/sources/mops/monthly_revenue.py
    startLine: 46
    endLine: 70
    digest: sha256:f09b7c835404b86a70efe39b46b152635682e5c93405e8956ac748abb56e106b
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

WHEN a caller requests a company's revenue report for a CE year-month (or the latest one), THE BAWAN SERVER SHALL POST MOPS t05st10_ifrs and RETURN the MonthlyRevenue — company name, the Gregorian period parsed from yymm, and every 項目 / 營業收入淨額 item in MOPS's order — or None when MOPS has none; a changed 項目 title or a row that does not match the titles raises UpstreamFormatError.

Derives from twsemcp.sources.mops.monthly-revenue.monthly-revenue