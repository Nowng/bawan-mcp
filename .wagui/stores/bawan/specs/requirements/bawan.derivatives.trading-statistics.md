---
id: bawan.derivatives.trading-statistics
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Trading Statistics
sources:
  - path: bawan-mcp/bawan/derivatives/taifex/trading_statistics.py
    startLine: 20
    endLine: 105
    digest: sha256:6d11f0501acbbb208988483a43fb46b202fbfa319d42cb2cf31a7dce29fb287d
    certainty: static
  - path: bawan-mcp/bawan/derivatives/taifex/trading_statistics.py
    startLine: 64
    endLine: 105
    digest: sha256:b1872aeee47c6e1ea2962b54990a867c2a902c0f84a04e1cdc97a7d8dd00d1b0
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

WHEN a caller requests annual trading-volume statistics for futures products (optional contract filter, default all), THE BAWAN SERVER SHALL fetch TAIFEX annual data and RETURN per product the year, annual volume, number of trading days, and average daily volume; IF the contract is unknown it SHALL report that and list available codes, and IF the feed is empty it SHALL report that no statistics were found; WHEN a caller requests monthly trading statistics for the futures (default) or options market, THE BAWAN SERVER SHALL fetch TAIFEX monthly data and RETURN per product category and month the total volume, month-end open interest, and buy/sell volumes broken down by trader type (individual, proprietary, investment trust, foreign, and futures proprietary traders); IF the feed is empty it SHALL report that no statistics were found.

Derives from twsemcp.tools.taifex.trading-statistics.get-annual-trading-volume, twsemcp.tools.taifex.trading-statistics.get-monthly-trading-statistics