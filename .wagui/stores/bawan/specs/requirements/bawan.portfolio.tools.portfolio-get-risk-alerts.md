---
id: bawan.portfolio.tools.portfolio-get-risk-alerts
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Get current portfolio risk alerts
sources:
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 283
    endLine: 306
    digest: sha256:e8b672a515a5c744360215f50f4bbf1fb1063378a24f5e5be3b4aa7d7849f098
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

WHEN a caller requests risk alerts, THE PORTFOLIO TOOL SHALL return sector-concentration, oversized-position, and drawdown-threshold alerts for the portfolio, or an empty status with no alerts when the portfolio holds no positions.