---
id: bawan.technical.service.get-bollinger
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Analyze Bollinger Bands for a ticker
sources:
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 248
    endLine: 274
    digest: sha256:4c4a4d69c5da4a179a73481ef0f18157a43ff0c0b7eefa8853b86ef288b7cba2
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

WHEN Bollinger Band analysis is requested, THE TECHNICAL SERVICE SHALL compute it over the prepared frame with optional period and std overrides, guard Close and the three band columns on the latest bar, and return the BollingerAnalysis.