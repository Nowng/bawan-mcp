---
id: bawan.macro.analytics.pct-rank
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Compute a percentile rank within a window
sources:
  - path: bawan-mcp/bawan/macro/analytics.py
    startLine: 313
    endLine: 320
    digest: sha256:0ea990fc3379792e1203ae070cbebd4f212b7bbca402a71e11d2279026429197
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

Computes the percentile rank (0–100) of the latest value within the lookback window as the share of earlier points strictly below it, returning None when fewer than 2 points are available.