---
id: bawan.portfolio.optimizer.optimize-hrp
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Optimize hierarchical risk parity portfolio
sources:
  - path: bawan-mcp/bawan/portfolio/optimizer.py
    startLine: 133
    endLine: 144
    digest: sha256:298c2b64f3f3731eba6db9ba5b966f49f7e0c10715331cf008e3aa8f118a0eed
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

WHEN a caller requests the hierarchical risk parity portfolio, THE PORTFOLIO OPTIMIZER SHALL feed HRPOpt the daily returns (the only objective that consumes returns rather than prices), clean and renormalize the weights, and RETURN them with diagnostics.