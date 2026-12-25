---
id: bawan.macro.tools.macro-derive
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Compute custom derived series from the cache
sources:
  - path: bawan-mcp/bawan/macro/tools.py
    startLine: 322
    endLine: 345
    digest: sha256:9c5e59ea8ff99d07df7ef422b33921f1fa5b6e7c4439514e2c16704eb0ddbb88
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

WHEN a caller requests a custom derived calculation, THE DERIVE TOOL SHALL compute yoy, mom, pct_rank, zscore, spread, ratio, or composite operations over cached series — legs referenced by source/code/dims or by an existing analysis tool's series key — honoring window, weights, and threshold parameters, and return the derived series with parameter metadata.