---
id: bawan.technical.service.impl-4
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Run the trend analysis implementation
sources:
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 305
    endLine: 308
    digest: sha256:1c0af691fbfc9070b755afe0cee463af2659c9f2035067108a8508d7dbafe152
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

Fetches the prepared frame, guards Close and sma_long on the most recent bar, and returns analyze_trend's result.