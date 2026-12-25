---
id: bawan.portfolio.tools.portfolio-add-position
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Add or average into a portfolio position
sources:
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 81
    endLine: 104
    digest: sha256:066b7a7949a42ac15f6e3a93b45823f843c1d03ef5274930f435dd0fbc6c57aa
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

WHEN a caller adds a position, THE PORTFOLIO TOOL SHALL add (or average into) the ticker in the named portfolio via the service, converting shares and price to Decimal, and return the position snapshot with status success, or an error status on failure.