---
id: bawan.backtest.strategies.signals.crossed-above
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Detect strict upward series crossings
sources:
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 414
    endLine: 420
    digest: sha256:60e88ce79bccbf567a7e1b45fa0a9529aef03a5273000d9fac495154e0219613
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

Returns a boolean Series marking bars where a is strictly above b now and was at or below b on the previous bar; NaN comparisons yield False, so warmup bars never emit an event.