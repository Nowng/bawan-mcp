---
id: bawan.marketdata.company-news
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Company News
sources:
  - path: bawan-mcp/bawan/market_data/company/news.py
    startLine: 66
    endLine: 75
    digest: sha256:5e9d974ff342d300f9b67d862992ae266f8014158314ccb7a8c7c2987977ae41
    certainty: static
  - path: bawan-mcp/bawan/market_data/company/news.py
    startLine: 13
    endLine: 75
    digest: sha256:92e278b471cc691bb6fcb3f2923ab94103c613c9faa37904f82319062d5fe3d6
    certainty: static
  - path: bawan-mcp/bawan/market_data/company/news.py
    startLine: 13
    endLine: 75
    digest: sha256:92e278b471cc691bb6fcb3f2923ab94103c613c9faa37904f82319062d5fe3d6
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

WHEN a caller requests TWSE event announcements with a top count (default 10, or 0 for all), THE BAWAN SERVER SHALL fetch the event list, truncate it to the requested count when positive, and RETURN the formatted records or an empty string; WHEN a caller requests TWSE news with optional Gregorian YYYYMMDD start and end dates, THE BAWAN SERVER SHALL default a missing date to the corresponding end of the month of the other date (both missing defaults to the current month, honoring leap years), convert the range to ROC dates, fetch the news list, filter items whose Date falls in the range, and RETURN the formatted records or an empty string; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the news and major-announcement tools (TWSE news lookup and TWSE events) with the MCP instance, using an injected API client or a singleton API client.

Derives from twsemcp.tools.company.news.get-twse-events, twsemcp.tools.company.news.get-twse-news, twsemcp.tools.company.news.register-tools