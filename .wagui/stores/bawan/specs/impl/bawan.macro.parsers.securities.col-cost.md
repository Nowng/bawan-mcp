---
id: bawan.macro.parsers.securities.col-cost
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.8
title: Penalize value against its column median
sources:
  - path: bawan-mcp/bawan/macro/parsers/securities.py
    startLine: 72
    endLine: 74
    digest: sha256:10d92b0060819ccea140373a9fd7dc740c53e9aff336b73b298eccc0e5abc6ec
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

Returns the log-deviation penalty of a candidate value against its column median when median-based scoring is active, and 0.0 otherwise.