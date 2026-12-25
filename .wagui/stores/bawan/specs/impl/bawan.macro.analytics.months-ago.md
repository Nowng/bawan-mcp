---
id: bawan.macro.analytics.months-ago
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Shift a date back by n months
sources:
  - path: bawan-mcp/bawan/macro/analytics.py
    startLine: 56
    endLine: 63
    digest: sha256:0274511f6d2397b7eba31f0f04a47b8d2cb5c179c369a999b4643977a9c2cccc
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

Shifts a YYYY-MM-DD date back by n months, clamping the day to the target month's length so month-end dates stay valid.