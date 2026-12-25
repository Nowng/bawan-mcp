---
id: bawan.marketdata.mops-investor-conference
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: MOPS Investor Conference
sources:
  - path: bawan-mcp/bawan/sources/mops/investor_conference.py
    startLine: 48
    endLine: 75
    digest: sha256:ba1f8e8486477cf61db44664ce35b0a6a7ec298890248fe08cfb7b137a009a4e
    certainty: static
  - path: bawan-mcp/bawan/market_data/mops/investor_conference.py
    startLine: 30
    endLine: 75
    digest: sha256:abd21759a087a48c50954c6052894a435f45867d57f2b50b52be96470ee9d404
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

WHEN a caller requests investor conferences of a market (sii / otc / rotc / pub) in a ROC year — optionally a month or a company — THE BAWAN SERVER SHALL POST the legacy ajax_t100sb02_1 page, flatten its two-row header and RETURN the conferences in MOPS's order, or an empty list when the page says 查無資料; a page without the table or a changed header raises UpstreamFormatError; WHEN a caller requests investor-conference (法說會) announcements for a market, year, optional month, and optional stock code, THE BAWAN SERVER SHALL validate the month is 1–12, fetch the matching conferences, sort them by conference date, apply limit/offset paging, and render each row with date, time, place, summary, briefing-file names, and website, or report that no data was found for the scope.

Derives from twsemcp.sources.mops.investor-conference.investor-conferences, twsemcp.tools.mops.investor-conference.get-investor-conferences