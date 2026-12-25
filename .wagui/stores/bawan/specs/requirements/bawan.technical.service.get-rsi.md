---
id: bawan.technical.service.get-rsi
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Analyze RSI for a ticker
sources:
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 208
    endLine: 220
    digest: sha256:9757ecd58f5dcedf00a100f7a9e8e278c7ca5155f74346a9ecaf71fedbcc983b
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

WHEN RSI analysis is requested for a ticker, THE TECHNICAL SERVICE SHALL compute it over the prepared frame with an optional period override, guard Close and rsi on the latest bar, and return the RSIAnalysis.