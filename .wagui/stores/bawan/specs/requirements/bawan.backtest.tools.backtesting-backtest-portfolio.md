---
id: bawan.backtest.tools.backtesting-backtest-portfolio
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Backtest one strategy across a portfolio
sources:
  - path: bawan-mcp/bawan/backtest/tools.py
    startLine: 324
    endLine: 365
    digest: sha256:4d8f3f2a4398c40ad0aadbf83c009e50c9715b9de71793e3d887a69d13a0e2c7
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

WHEN a caller backtests one strategy across multiple symbols, THE PORTFOLIO-BACKTEST TOOL SHALL run mode "combined" as ONE joint simulation sharing a single cash pool where every entry deploys position_size of current total equity, or mode "independent" as per-symbol capital slices with per-symbol averaged returns and the worst constituent drawdown; any other mode is rejected with an error payload.