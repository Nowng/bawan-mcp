---
id: bawan.portfolio.optimizer.diagnostics
type: impl-note
ears: null
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Compute portfolio diagnostics
sources:
  - path: bawan-mcp/bawan/portfolio/optimizer.py
    startLine: 72
    endLine: 85
    digest: sha256:f8e4bd13c92ad903d3b03514076b08cc08c99556515269e12749db01fc948aba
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

Returns expected_return, volatility, and sharpe_ratio for the given weights, computed with pypfopt portfolio_performance on the same annualized mu/cov so diagnostics are comparable across objectives.