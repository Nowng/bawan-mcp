---
id: bawan.marketdata.sitca-client
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: SITCA Fund Holdings Client
sources:
  - path: bawan-mcp/bawan/sources/sitca/client.py
    startLine: 35
    endLine: 44
    digest: sha256:4138ae309d4402cb801d6c4a58f31ebd5983039417e3572ea401a23c9bfae15a
    certainty: static
  - path: bawan-mcp/bawan/sources/sitca/client.py
    startLine: 152
    endLine: 163
    digest: sha256:b39a4d81675568a44fbe0c2829712111a1d2ca9629c64307085bfaaa85bb7210
    certainty: static
  - path: bawan-mcp/bawan/sources/sitca/client.py
    startLine: 98
    endLine: 104
    digest: sha256:dfcc0ec21cc1cbe3cd987c0e074ca48af604fbad801d171fc44beaaffd83f782
    certainty: static
  - path: bawan-mcp/bawan/sources/sitca/client.py
    startLine: 113
    endLine: 142
    digest: sha256:4aa75f8fedd720ac3216095d6d564d8c41563f3b886b7edb337112bfc64a3564
    certainty: static
  - path: bawan-mcp/bawan/sources/sitca/client.py
    startLine: 47
    endLine: 63
    digest: sha256:c65cb193a7125264b1fd9d8ef0c1a7a546ee4a2a7c7afdee44c116ae90b627f9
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

WHEN a SITCA ETF query page is read, THE SITCA CLIENT SHALL return the data months its ddlYM menu offers, and RAISE ValueError when the menu is missing because the page may have been redesigned; WHEN holdings for one SITCA class and period are requested, THE SITCA CLIENT SHALL first post the period select back (carrying the page's hidden __VIEWSTATE fields and __EVENTTARGET ddlQ_YM), then query by class code with BtnQuery, and return the parsed holdings — skipping the postback silently returns the wrong issuer's funds; WHEN a SITCA holdings page is read, THE SITCA CLIENT SHALL return its deduplicated YYYYMM periods newest first, and RAISE ValueError when the period menu is missing; WHEN a holdings result page is parsed, THE SITCA CLIENT SHALL return (header, {fund name: holding rows}) from the DTHeader table, assigning rows one cell short — the rowspan continuation of the fund name — to the fund above; WHEN a SITCA ETF result page is queried for a month, THE SITCA CLIENT SHALL return the grid's header row plus data rows (dropping the 合計 row), filtered by 證券代號 or 基金統編 when given, and return an empty list when the grid is missing or does not start with 序號.

Derives from twsemcp.utils.sitca.available-months, twsemcp.utils.sitca.holdings-by-class, twsemcp.utils.sitca.holdings-months, twsemcp.utils.sitca.parse-holdings, twsemcp.utils.sitca.query-rows