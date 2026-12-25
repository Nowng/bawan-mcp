---
id: bawan.portfolio.tools.portfolio-check-position-risk
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Run pre-trade position risk check
sources:
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 241
    endLine: 260
    digest: sha256:069b03ede1c3dca46bd6cf17d137bf55772f0f8215799940db2ae548583dc093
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

WHEN a caller checks position risk, THE PORTFOLIO TOOL SHALL compare current versus projected portfolio risk if the given shares of the ticker were added at the entry price, returning the result with status success and the portfolio name, or an error status.