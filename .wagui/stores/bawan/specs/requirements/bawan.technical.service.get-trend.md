---
id: bawan.technical.service.get-trend
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Analyze trend for a ticker
sources:
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 302
    endLine: 310
    digest: sha256:acbd563923b90e222a27f81c7656f2b27803b3a6b8143f634aa1a2751dbdcd2b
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

WHEN trend analysis is requested, THE TECHNICAL SERVICE SHALL compute it over the prepared frame, guard Close and sma_long on the latest bar so a resting score never reads as a real bearish reading, and return the TrendAnalysis.