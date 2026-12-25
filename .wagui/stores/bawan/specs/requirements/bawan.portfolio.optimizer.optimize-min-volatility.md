---
id: bawan.portfolio.optimizer.optimize-min-volatility
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Optimize minimum-volatility portfolio
sources:
  - path: bawan-mcp/bawan/portfolio/optimizer.py
    startLine: 102
    endLine: 112
    digest: sha256:6f68b0e7db4c6c5e56b34897f9294effc1ee3a9dfc5e15c5c9621a522fdef002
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

WHEN a caller requests the global minimum-volatility portfolio, THE PORTFOLIO OPTIMIZER SHALL solve a long-only EfficientFrontier for minimum volatility on the annualized mu/cov and RETURN renormalized weights with diagnostics.