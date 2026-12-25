---
id: bawan.technical.service.get-stochastic
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Analyze stochastic oscillator for a ticker
sources:
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 276
    endLine: 300
    digest: sha256:13655920dd2b50039391941d7dc9cb12080db7718c7d0fded535d814e9baa131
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

WHEN stochastic analysis is requested, THE TECHNICAL SERVICE SHALL compute it over the prepared frame with optional K period, D period, and smoothing overrides, guard Close, stoch_k, and stoch_d on the latest bar, and return the StochasticAnalysis.