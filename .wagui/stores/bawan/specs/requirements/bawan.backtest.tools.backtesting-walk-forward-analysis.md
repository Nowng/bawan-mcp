---
id: bawan.backtest.tools.backtesting-walk-forward-analysis
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Run walk-forward robustness analysis
sources:
  - path: bawan-mcp/bawan/backtest/tools.py
    startLine: 240
    endLine: 261
    digest: sha256:161c408bb8d3b929ae9b34b11345855f3484302fa552d1836ad13078a537d220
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

WHEN a caller requests walk-forward analysis, THE WALK-FORWARD TOOL SHALL roll the strategy forward through repeated optimize/test windows (defaults: window_size 252, step_size 63) via the backtesting service to gauge robustness, returning the result or an error payload.