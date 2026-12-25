---
id: bawan.backtest.tools.backtesting-export-signals
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Export strategy signals as factor records
sources:
  - path: bawan-mcp/bawan/backtest/tools.py
    startLine: 170
    endLine: 211
    digest: sha256:d3c9f99b4975a8bcf302dde6055d4911631976463f4700818beca1d5631b2d94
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

WHEN a caller exports a strategy's signal, THE SIGNAL-EXPORT TOOL SHALL return one flat {ticker, date, value: 1.0|0.0} record per bar — shaped for the factor domain's IC/quantile/turnover tools — without running a backtest or persisting anything, plus a record count; failures surface as error payloads.