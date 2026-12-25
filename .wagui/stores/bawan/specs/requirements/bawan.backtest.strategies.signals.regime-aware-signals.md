---
id: bawan.backtest.strategies.signals.regime-aware-signals
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Emit regime-switched trend and reversion signals
sources:
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 321
    endLine: 360
    digest: sha256:c413ba2342013a46597c52e31dbfee139603290528fc3f60b756eda435ff8f6d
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

WHEN the regime_aware strategy is dispatched, THE SIGNAL GENERATOR SHALL classify each bar as trending or ranging by comparing absolute trend strength against a threshold (default window 50, threshold 0.02), apply SMA trend-following entries and exits in trending bars and Bollinger-style mean-reversion entries and exits built from the long SMA plus or minus two rolling volatility in ranging bars, combine the branches, and fill warmup NaN with False without delegating to the ML RegimeAwareStrategy class.