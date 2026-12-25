---
id: bawan.technical.service.impl-6
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Run the volume analysis implementation
sources:
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 326
    endLine: 329
    digest: sha256:a091b5f104c2f775b35aab6715ca390930db45567b962a2a4dee6b429ea97dd9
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

Fetches the prepared frame, guards Close and Volume on the most recent bar, and returns analyze_volume's result.