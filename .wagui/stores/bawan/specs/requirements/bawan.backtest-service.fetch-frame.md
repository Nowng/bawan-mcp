---
id: bawan.backtest-service.fetch-frame
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Fetch and normalize symbol OHLCV frame
sources:
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 117
    endLine: 126
    digest: sha256:5d083952710ca70c1a4fe1067080fc169a17041eadddea63d90e45ab72504116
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

WHEN a symbol's price history is needed, THE BACKTESTING SERVICE SHALL fetch the [start, end] OHLCV frame, rename all columns to lowercase, and raise ValueError when the fetch is empty.