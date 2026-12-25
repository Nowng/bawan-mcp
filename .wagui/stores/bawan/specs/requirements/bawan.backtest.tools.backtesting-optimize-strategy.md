---
id: bawan.backtest.tools.backtesting-optimize-strategy
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Grid-search strategy parameters
sources:
  - path: bawan-mcp/bawan/backtest/tools.py
    startLine: 214
    endLine: 237
    digest: sha256:ef18c67575ac50c1827241de712f4d6a81c1a733c2c2482bcb8a6990fc95be29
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

WHEN a caller requests parameter optimization, THE OPTIMIZE-STRATEGY TOOL SHALL grid-search the strategy's parameters — for sma_cross, rsi, macd, bollinger, or momentum only — via the backtesting service against the chosen optimization metric and level, returning the top-N results or an error payload.