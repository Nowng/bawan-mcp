---
id: bawan.marketdata.tpex-ex-daily-q
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch OTC ex-rights/ex-dividend results
sources:
  - path: bawan-mcp/bawan/sources/tpex/ex_daily_q.py
    startLine: 63
    endLine: 108
    digest: sha256:740350d01b1c044f141fdade91765bc55c797426100b70f917576060db5bb8dd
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

WHEN a caller requests ex-rights / ex-dividend results for a date range (both None = today and the next trading day), THE EX-DAILY-Q SOURCE SHALL fetch TPEx's bulletin/exDailyQ reply, find columns by name and RETURN every result's date, prices, rights/dividend values, limits, dividends and capital-increase fields with TPEx's stat and period, passing a non-ok stat through with empty results; it raises UpstreamFormatError when the reply's shape, columns or date format changed.

Derives from twsemcp.sources.tpex.ex-daily-q.otc-exright-results