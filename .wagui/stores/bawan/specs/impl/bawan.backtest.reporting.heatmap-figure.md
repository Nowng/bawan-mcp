---
id: bawan.backtest.reporting.heatmap-figure
type: impl-note
ears: null
status: confirmed
nature: presentation
origin: inferred
confidence: 0.9
title: Render the monthly returns heatmap
sources:
  - path: bawan-mcp/bawan/backtest/reporting.py
    startLine: 173
    endLine: 182
    digest: sha256:422dbdf2834226fa061620d25dcf84e33b37a3d913afc8dd32b6efc3b47b0f18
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

Builds a plotly heatmap of the year × month monthly-returns frame using the RdYlGn colorscale and returns it as an HTML div.