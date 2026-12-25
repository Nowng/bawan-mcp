---
id: bawan.macro.analytics.zscore
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Compute a z-score over a window
sources:
  - path: bawan-mcp/bawan/macro/analytics.py
    startLine: 323
    endLine: 333
    digest: sha256:40daa2b23b1a4b6ef55b19e86ce75d602393dd0371181871d7a602465f7f8e83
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

Computes (latest − mean) / standard deviation over the window's values using population variance, returning None when fewer than 2 points are available or the variance is zero.