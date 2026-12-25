---
id: bawan.marketdata.otc-valuation-holdings
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: OTC Valuation & Foreign Holdings
sources:
  - path: bawan-mcp/bawan/market_data/otc/valuation_holdings.py
    startLine: 65
    endLine: 96
    digest: sha256:77afebfa0debb1792766fd9568cb6095e8280dcc2b93a86667b3cf91dd0bf269
    certainty: static
  - path: bawan-mcp/bawan/market_data/otc/valuation_holdings.py
    startLine: 30
    endLine: 61
    digest: sha256:f4bec64062934dd1351bdc511abdeee9b31179ae970292be5e8e27e0298c6776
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

WHEN a caller queries foreign investor holding ratios for OTC stocks with an optional date, stock code, name, limit, and offset, THE BAWAN SERVER SHALL fetch the holdings report for the latest or a past trading day, filter by code or name, sort by holding ratio descending, paginate, and render each stock's foreign holding ratio, remaining investable ratio, investment limit, and held/issued shares with any note, or report that no data exists; WHEN a caller queries OTC stocks' P/E ratio, dividend yield, and price-to-book ratio with an optional date, stock code, name, limit, and offset, THE BAWAN SERVER SHALL fetch the valuation report for the latest or a past trading day, filter by code or name, paginate, and render each stock's ratios with its dividend year and fiscal basis, or report that no data exists.

Derives from twsemcp.tools.otc.valuation-holdings.get-otc-foreign-holdings, twsemcp.tools.otc.valuation-holdings.get-otc-valuation