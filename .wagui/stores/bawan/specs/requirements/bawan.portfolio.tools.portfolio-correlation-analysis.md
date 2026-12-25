---
id: bawan.portfolio.tools.portfolio-correlation-analysis
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Analyze ticker correlation and diversification
sources:
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 199
    endLine: 215
    digest: sha256:f65b53233a75a16f8eee87584bf52b160b97083f4a142d7d7ccb8cc8142d5b36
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

WHEN a caller requests correlation analysis, THE PORTFOLIO TOOL SHALL return the correlation matrix and diversification metrics for the given tickers, or the portfolio's holdings when tickers is omitted (requiring at least 2 holdings), with status success or error.