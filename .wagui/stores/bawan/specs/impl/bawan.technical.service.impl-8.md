---
id: bawan.technical.service.impl-8
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Run the full-analysis implementation
sources:
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 365
    endLine: 393
    digest: sha256:4f6e56d7c7165cfba65f49a2930da2912efa08f32fa5901ad6a84f8efd2026c5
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

Guards the prepared frame, runs the trend, RSI, MACD, stochastic, Bollinger, volume, levels, and outlook analyses, and assembles the FullTechnicalAnalysis payload.