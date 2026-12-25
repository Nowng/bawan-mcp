---
id: bawan.backtest.reporting.render-report-html
type: requirement
ears: event
status: confirmed
nature: presentation
origin: explicit
confidence: 0.9
title: Render the self-contained HTML report
sources:
  - path: bawan-mcp/bawan/backtest/reporting.py
    startLine: 185
    endLine: 199
    digest: sha256:3e262b6a3b47e2192cef41a2d543a77ee8b1320c076bfdef7c319ccac71cc13c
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
---

WHEN normalized report data plus strategy, symbol, and timestamp are supplied, THE REPORT GENERATOR SHALL render the jinja2 report template into the full self-contained HTML report, embedding the stats rows and the equity, drawdown, and heatmap chart divs.