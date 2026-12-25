---
id: bawan.backtest-service.backtest-portfolio
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Backtest one strategy across a symbol portfolio
sources:
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 370
    endLine: 540
    digest: sha256:3bf746a2f96f1eddac3062d9e00c881f9a6dde9179aca9988ffc2ab95bf479aa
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

WHEN backtest_portfolio is called, THE BACKTESTING SERVICE SHALL validate the mode, then either run one joint vectorbt simulation sharing a single cash pool (combined) or backtest each symbol on its own initial_capital * position_size slice and average the results (independent), isolating per-symbol failures and raising ValueError only when no symbol could be backtested.