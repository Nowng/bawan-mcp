---
id: bawan.backtest.strategies.signals.crossed-below
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Detect strict downward series crossings
sources:
  - path: bawan-mcp/bawan/backtest/strategies/signals.py
    startLine: 423
    endLine: 428
    digest: sha256:e6e5db23a507c3efa996a97d7298a18378be19dce6714e5f0d7f41bf1a0734b4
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

Returns a boolean Series marking bars where a is strictly below b now and was at or above b on the previous bar.