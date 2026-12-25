---
id: bawan.backtest.walk-forward
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Run walk-forward analysis on one symbol
sources:
  - path: bawan-mcp/bawan/backtest/service_walk_forward.py
    startLine: 42
    endLine: 129
    digest: sha256:66cefad2de676ca34228f3ae843c7b01105c92cb30660a9cef37923b39341bb7
    certainty: static
edges: []
review:
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
---

WHEN a walk_forward_analysis request arrives, THE BACKTESTING SERVICE SHALL roll 504-day optimization windows followed by test windows of window_size days (default 252) stepped by step_size days (default 63) over a 1095-day default range, optimize parameters on each window via the coarse grid, backtest out-of-sample with the best parameters, and RETURN a WalkForwardResult with per-period in/out-sample metrics, average return/Sharpe/drawdown, consistency, and a robustness summary; a window with no valid optimization candidates raises ValueError.

Derives from maverick.backtesting.service-walk-forward.walk-forward-analysis