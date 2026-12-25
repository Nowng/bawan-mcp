---
id: bawan.backtest.types.ensemble-summary
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Define ensemble summary payload
sources:
  - path: bawan-mcp/bawan/backtest/types.py
    startLine: 483
    endLine: 489
    digest: sha256:0edd01fc066a21648225fa81a9626aba894e4e2fd047f039f7537e1637960a5d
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

Pydantic payload summarizing an ensemble run: symbols tested, base strategies, weighting method, average return, total trades, and average trades per symbol.