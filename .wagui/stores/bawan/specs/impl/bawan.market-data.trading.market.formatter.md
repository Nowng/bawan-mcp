---
id: bawan.market-data.trading.market.formatter
type: impl-note
ears: null
status: confirmed
nature: presentation
origin: inferred
confidence: 0.9
title: Format one after-hours trading row
sources:
  - path: bawan-mcp/bawan/market_data/trading/market.py
    startLine: 210
    endLine: 216
    digest: sha256:896e1d3f8c39479f6a4224e64637cfbf68f799b3665574cfe4b593aadf5d0621
    certainty: static
edges: []
review:
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

Renders one after-hours trading record as a stock name/code line with trade price, volume, and trade value, defaulting missing fields to N/A.