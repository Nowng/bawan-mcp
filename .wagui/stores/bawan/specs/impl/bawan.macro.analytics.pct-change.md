---
id: bawan.macro.analytics.pct-change
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Compute a percentage change
sources:
  - path: bawan-mcp/bawan/macro/analytics.py
    startLine: 50
    endLine: 53
    digest: sha256:c038c61850d5b39f37b9d68551b24474d05fdf3c330b4b53b76c5c4969e9d13f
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

Computes the percentage change from a previous to a current value rounded to 2 decimals, returning None when either value is missing or the previous value is zero.