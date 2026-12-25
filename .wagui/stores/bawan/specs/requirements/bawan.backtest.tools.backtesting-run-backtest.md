---
id: bawan.backtest.tools.backtesting-run-backtest
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Run a single-strategy backtest
sources:
  - path: bawan-mcp/bawan/backtest/tools.py
    startLine: 74
    endLine: 115
    digest: sha256:3141155f9292bd1e490d7b42aeda46b4e1c2c213e53f361b0df1057ba9fc9de0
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

WHEN a caller requests a single-strategy backtest for a symbol with a strategy name, date range, initial capital, and strategy parameters, THE RUN-BACKTEST TOOL SHALL delegate to the backtesting service and RETURN a success payload carrying metrics, trades, and analysis, or an error payload with the exception message if the service raises.