---
id: bawan.backtest.strategies.signals.rsi-signals
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Emit RSI oversold entries and overbought exits
sources:
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 132
    endLine: 146
    digest: sha256:e7a6b071e0ca123900d9d230212849443c86080fb32795d0f993a369e143f207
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

WHEN the RSI strategy is dispatched, THE SIGNAL GENERATOR SHALL compute RSI over close with the configured period (default 14) and emit entry signals when RSI crosses down through the oversold threshold (default 30) and exit signals when RSI crosses up through the overbought threshold (default 70).