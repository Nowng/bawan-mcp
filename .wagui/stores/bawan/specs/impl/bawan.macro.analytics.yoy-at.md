---
id: bawan.macro.analytics.yoy-at
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Compute year-over-year change at an index
sources:
  - path: bawan-mcp/bawan/macro/analytics.py
    startLine: 66
    endLine: 71
    digest: sha256:9bab41c650bda91ef86e2611ad72caf7b8f2fc56fddc52b72a74af45b6203570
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

Computes the percentage change of series[idx] against the same month one year earlier via YYYY-MM-DD date arithmetic, returning None when the prior-year point is missing.