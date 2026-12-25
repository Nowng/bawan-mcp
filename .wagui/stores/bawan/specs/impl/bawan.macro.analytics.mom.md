---
id: bawan.macro.analytics.mom
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Compute the latest month-over-month change
sources:
  - path: bawan-mcp/bawan/macro/analytics.py
    startLine: 301
    endLine: 310
    digest: sha256:7dec1e5b1c7ed2eabbef62b0d072474d7f812d47f23c11b5657848c9d0deb97c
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

Computes the latest month-over-month percentage change, returning None unless the last two observations are exactly one month apart.