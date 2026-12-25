---
id: bawan.portfolio.tools.portfolio-clear-portfolio
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Clear portfolio only with explicit confirmation
sources:
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 144
    endLine: 160
    digest: sha256:dc208019dd3ed9d971eac3ea2713344f474493d929318116e6d045a3de4a0779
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

WHEN a caller clears the portfolio, THE PORTFOLIO TOOL SHALL refuse with an error status unless confirm=True is set, and otherwise remove every position via the service, returning the cleared count with status success.