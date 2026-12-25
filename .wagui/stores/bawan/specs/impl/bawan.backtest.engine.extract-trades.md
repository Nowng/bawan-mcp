---
id: bawan.backtest.engine.extract-trades
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Extract trade records
sources:
  - path: bawan-mcp/bawan/backtest/engine.py
    startLine: 276
    endLine: 301
    digest: sha256:eaca2e8dc595d364ac39f38bc801d7ff2b6a65e1f7d6c69964f432feb47dea87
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

Maps the portfolio's readable trade records to TradeRecord objects via model_validate with a dict (the reserved 'return' field is supplied by its alias), returning an empty list when there are no trades.