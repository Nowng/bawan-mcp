---
id: bawan.backtest.strategies.signals.breakout-signals
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Emit rolling channel breakout entries and exits
sources:
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 247
    endLine: 260
    digest: sha256:0f30c356685e573d63590aad710a7d75fb29dbbadf4314059ddc1cd8e2624fd1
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

WHEN the breakout strategy is dispatched, THE SIGNAL GENERATOR SHALL track rolling maximum and minimum channels over close (default lookback 20 and exit_lookback 10) and emit entry signals when close exceeds the prior upper channel and exit signals when close falls below the prior lower channel.