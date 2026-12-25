---
id: bawan.technical.service.impl-7
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Run the resample implementation
sources:
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 352
    endLine: 354
    digest: sha256:e96e0e6b92da129b29ef43c55baa3942bf6747d5b6d6b307729e84ef7a75bd27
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

Fetches the raw daily history over the computed window and resamples it to the requested frequency.