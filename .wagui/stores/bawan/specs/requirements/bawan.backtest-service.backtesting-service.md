---
id: bawan.backtest-service.backtesting-service
type: requirement
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Backtest domain service over injected market data
sources:
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 85
    endLine: 594
    digest: sha256:dcc608b1c5f759510aa6fa5ec6219400c616c21eab912da0d9917e5f20c30442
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

THE BACKTESTING SERVICE SHALL fetch price history through the injected market-data source, generate strategy signals, and run the pure engine/analysis/optimization functions for every backtesting MCP tool, persisting no results.