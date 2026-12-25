---
id: bawan.portfolio.optimizer.annualized
type: impl-note
ears: null
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Annualize prices to mu and cov
sources:
  - path: bawan-mcp/bawan/portfolio/optimizer.py
    startLine: 33
    endLine: 39
    digest: sha256:9384b328e52154cc0d93e16528b8b9dcee832d38059361c60e25f4b0a6d833bb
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

Returns the annualized mean historical returns and sample covariance of the price frame — the shared pypfopt input; prices go in and pct_change happens inside pypfopt.