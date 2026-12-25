---
id: bawan.market-data.market.broker.register-tools
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Register broker tools with the MCP instance
sources:
  - path: bawan-mcp/bawan/market_data/market/broker.py
    startLine: 79
    endLine: 83
    digest: sha256:e9378fa37e5552c2ef046738bea8a0140fbe8b00acbb7ed8cf2bea9b74c21bb6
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

Registers every ListToolSpec in BROKER_TOOLS with the given FastMCP instance via create_list_tool, passing the optional TWSEAPIClient through to each generated list tool.