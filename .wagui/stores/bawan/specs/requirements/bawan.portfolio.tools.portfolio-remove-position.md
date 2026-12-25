---
id: bawan.portfolio.tools.portfolio-remove-position
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Remove shares from a position
sources:
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 122
    endLine: 141
    digest: sha256:79431c338ef33e277079f556a3401db35759b783302651c36c536af5f44b7857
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

WHEN a caller removes from a ticker, THE PORTFOLIO TOOL SHALL remove the given share count (or the entire position when omitted) via the service and return the result with status success, or an error status on failure.