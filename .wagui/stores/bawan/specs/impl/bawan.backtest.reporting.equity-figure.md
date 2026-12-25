---
id: bawan.backtest.reporting.equity-figure
type: impl-note
ears: null
status: confirmed
nature: presentation
origin: inferred
confidence: 0.9
title: Render the equity curve chart
sources:
  - path: bawan-mcp/bawan/backtest/reporting.py
    startLine: 157
    endLine: 162
    digest: sha256:6a11034cc9f58727fbed189ff663ed94d85578f662e504a9f1ad0c56667fad7c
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

Builds a plotly line figure of the equity curve and returns it as an HTML div, embedding plotly.js when embed_plotlyjs is set.