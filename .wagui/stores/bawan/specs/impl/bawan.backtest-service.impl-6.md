---
id: bawan.backtest-service.impl-6
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Implement the independent portfolio mode
sources:
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 480
    endLine: 538
    digest: sha256:a125650164fdba19e60ca9f7868149f782e54708a537d4a20b2f1dfe8f815009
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

Implements the independent mode: backtests each symbol on its initial_capital * position_size slice with bounded concurrency, averages total return and Sharpe, takes the worst (most negative) drawdown, and reports per-symbol failures.