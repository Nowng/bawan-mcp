---
id: bawan.portfolio.tools.portfolio-get-regime-adjusted-sizing
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Get market-regime-adjusted position sizing
sources:
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 263
    endLine: 280
    digest: sha256:a09754b5cb40b0e350cd843106285ee8562dbde647713e7ad39a5aa7e65fa7d7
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

WHEN a caller requests regime-adjusted sizing, THE PORTFOLIO TOOL SHALL return position size scaled by the current SPY-detected market regime — full risk in bull, 75% in choppy/transitional, 50% in bear — with status success or error.