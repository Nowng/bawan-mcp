---
id: bawan.backtest.types.ensemble-backtest-result
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Define ensemble backtest result payload
sources:
  - path: bawan-mcp/bawan/backtest/types.py
    startLine: 497
    endLine: 504
    digest: sha256:499944e0d7e7fc110a49022243a43480c42d05c9e0ca528430a72bf6fbc45564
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

Pydantic payload for create_strategy_ensemble carrying the ensemble summary, per-symbol individual results, final strategy weights, strategy performance analysis, and skipped symbols (defaulting to an empty list).