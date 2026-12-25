---
id: bawan.technical.service.get-volume
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Analyze volume for a ticker
sources:
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 323
    endLine: 331
    digest: sha256:4728f353785359bbe0a65ffc5f534aa91a432ed966b8e746b1ae75ea50914203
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

WHEN volume analysis is requested, THE TECHNICAL SERVICE SHALL compute it over the prepared frame, guard Close and Volume on the latest bar, and return the VolumeAnalysis.