---
id: bawan.portfolio.tools.portfolio-compare-tickers
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Compare tickers or portfolio holdings side by side
sources:
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 181
    endLine: 196
    digest: sha256:3a60538948bebab46da538f10424b9068a3a81ccea4c872405478317f65aef73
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

WHEN a caller requests a comparison, THE PORTFOLIO TOOL SHALL compare the given tickers side by side, or the portfolio's holdings when tickers is omitted (requiring at least 2 holdings), returning the service result with status success or error.