---
id: bawan.portfolio.optimizer.optimize-efficient-risk
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Optimize efficient-risk portfolio
sources:
  - path: bawan-mcp/bawan/portfolio/optimizer.py
    startLine: 115
    endLine: 130
    digest: sha256:11f1af9ef5733c59101348cf64dbf5af58854e5395e85ec470f3d8f8c64b9536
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

WHEN a caller requests the efficient-risk portfolio for a volatility target, THE PORTFOLIO OPTIMIZER SHALL maximize expected return subject to that volatility cap on a long-only EfficientFrontier, and RAISE ValueError when the target is infeasible (below minimum volatility).