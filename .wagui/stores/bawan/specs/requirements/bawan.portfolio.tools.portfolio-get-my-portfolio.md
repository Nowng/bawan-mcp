---
id: bawan.portfolio.tools.portfolio-get-my-portfolio
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Get full portfolio snapshot with live prices
sources:
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 107
    endLine: 119
    digest: sha256:327202684d2e02e297bb79a778661587d9a0b561093d7673fbbc8d733008c9a1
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

WHEN a caller requests the portfolio, THE PORTFOLIO TOOL SHALL return every position plus live-priced metrics for the named portfolio, tagged with status success, or an error status on failure.