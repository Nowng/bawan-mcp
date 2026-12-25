---
id: bawan.backtest.reporting.drawdown-figure
type: impl-note
ears: null
status: confirmed
nature: presentation
origin: inferred
confidence: 0.9
title: Render the drawdown chart
sources:
  - path: bawan-mcp/bawan/backtest/reporting.py
    startLine: 165
    endLine: 170
    digest: sha256:9959c1658e4dcf2bc18802d421db2582693548b848527b4238bb09e8111fae06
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

Builds a plotly filled area figure of the drawdown series and returns it as an HTML div without embedding plotly.js.