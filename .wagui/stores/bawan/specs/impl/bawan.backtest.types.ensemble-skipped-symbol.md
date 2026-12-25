---
id: bawan.backtest.types.ensemble-skipped-symbol
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Define ensemble skipped symbol payload
sources:
  - path: bawan-mcp/bawan/backtest/types.py
    startLine: 492
    endLine: 494
    digest: sha256:ac56b473ab3806ee61b2e2802975b60b2ec5ef9840e228d404818135abe4e6db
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

Pydantic payload for a symbol skipped by create_strategy_ensemble, with the reason restricted to fetch_failed, insufficient_history, or symbol_limit.