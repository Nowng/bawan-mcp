---
id: bawan.portfolio.optimizer.optimize-max-sharpe
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Optimize maximum Sharpe portfolio
sources:
  - path: bawan-mcp/bawan/portfolio/optimizer.py
    startLine: 88
    endLine: 99
    digest: sha256:785da2047c95054f908e5a89eaf518947af94623c6102e8d0496f1708d3d8171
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

WHEN a caller requests the maximum-Sharpe (tangency) portfolio, THE PORTFOLIO OPTIMIZER SHALL build a long-only EfficientFrontier on the annualized mu/cov of the price frame, maximize Sharpe at the given risk-free rate, and RETURN renormalized weights with diagnostics.