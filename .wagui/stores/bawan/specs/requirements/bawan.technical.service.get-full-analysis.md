---
id: bawan.technical.service.get-full-analysis
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Produce the full technical analysis
sources:
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 360
    endLine: 395
    digest: sha256:8d2bb4d4573af645132917363f2645ebbaf9955b18e112294ea2b7166301aef9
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

WHEN a full technical analysis is requested, THE TECHNICAL SERVICE SHALL guard Close and sma_long, then run every analysis plus support/resistance and the outlook, assembling a FullTechnicalAnalysis with the current price rounded to two decimals and analysis metadata.