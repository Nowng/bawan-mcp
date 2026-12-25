---
id: bawan.portfolio.tools.portfolio-risk-adjusted-analysis
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Run ATR-based risk-adjusted position analysis
sources:
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 163
    endLine: 178
    digest: sha256:5b2bee741f39e7f9b06a9ba08c0e5dde692703176656dadd4fd005f993daab6e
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

WHEN a caller requests risk-adjusted analysis, THE PORTFOLIO TOOL SHALL return ATR-based position sizing, stop, and target for the ticker at the given risk level, plus an existing-position block when the portfolio already holds it, with status success or error.