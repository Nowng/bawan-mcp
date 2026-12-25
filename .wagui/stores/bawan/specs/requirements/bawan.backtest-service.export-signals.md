---
id: bawan.backtest-service.export-signals
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Export strategy entry signals as factor records
sources:
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 544
    endLine: 594
    digest: sha256:344ea11e64cc49c1a3d32702d685e3d806371eb2b5f23585d9d5b3edfb7adc31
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

WHEN export_signals is called, THE BACKTESTING SERVICE SHALL run the strategy's entries signal over the symbol's frame and emit one {ticker, date, value} record per bar for factor-domain consumers, coercing warmup NaN values to 0.0, without running a backtest or persisting anything.