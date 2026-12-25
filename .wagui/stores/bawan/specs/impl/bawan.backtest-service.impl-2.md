---
id: bawan.backtest-service.impl-2
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Implement the optimize_strategy body
sources:
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 223
    endLine: 236
    digest: sha256:5d18737bcb7d65bcf3ac82032f0c9ccda4dc79386d4d63b45aba080922bfb3d3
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

Implements optimize_strategy: fetches the frame for the resolved range, builds the parameter grid via optimization.generate_param_grid, and delegates to engine.optimize_parameters with the chosen metric, top_n, and service settings.