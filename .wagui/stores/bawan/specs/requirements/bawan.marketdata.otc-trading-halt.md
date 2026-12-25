---
id: bawan.marketdata.otc-trading-halt
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: OTC Trading Halt
sources:
  - path: bawan-mcp/bawan/market_data/otc/trading_halt.py
    startLine: 50
    endLine: 77
    digest: sha256:de8688e82dcb2058067271bc9310e305fba04e908e3a62b61492f69a23e44f7d
    certainty: static
  - path: bawan-mcp/bawan/market_data/otc/trading_halt.py
    startLine: 19
    endLine: 46
    digest: sha256:98998b6d4ab3d03cfc48778c6b09efecefa91241c12ddaf2efa32f584c371f93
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

WHEN a caller queries OTC disposal (處置股票) stocks with an optional stock code, THE BAWAN SERVER SHALL fetch the disposal list from the TPEx OpenAPI endpoint, filter by code when given, and render each disposed stock's code, name, disposal period, and reasons, or report that the list is empty or the stock is not on it; WHEN a caller queries OTC trading-warning (注意股票) stocks with an optional stock code, THE BAWAN SERVER SHALL fetch the warning list from the TPEx OpenAPI endpoint, filter by code when given, and render each warned stock's code, name, close price, and warning reason, or report that the list is empty or the stock is not on it.

Derives from twsemcp.tools.otc.trading-halt.get-otc-disposal-stocks, twsemcp.tools.otc.trading-halt.get-otc-warning-stocks