---
id: bawan.macro.analytics.yoy-abs
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Compute absolute year-over-year change
sources:
  - path: bawan-mcp/bawan/macro/analytics.py
    startLine: 74
    endLine: 80
    digest: sha256:6076ec9a4223bad0b6e1b1f71c0767d3a4405d8a8c6e254b951fbdf946756a72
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

Computes the absolute change of a value against the same month a year earlier, rounded to 3 decimals, defaulting to the latest observation; intended for rates already in % units. Returns None when the prior-year point is missing.