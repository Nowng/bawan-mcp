---
id: bawan.portfolio.tools.portfolio-get-risk-dashboard
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Get portfolio risk dashboard
sources:
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 218
    endLine: 238
    digest: sha256:7f048cebb46e87a9a7ee289bb6f73c248953a312b872fb4f3412533b2385e2a5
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

WHEN a caller requests the risk dashboard, THE PORTFOLIO TOOL SHALL return total value, sector concentration, parametric VaR at 95/99, and total unrealized P&L for the portfolio, or an empty status when the portfolio holds no positions.