---
id: bawan.backtest.engine.trade-duration
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Compute trade holding duration
sources:
  - path: bawan-mcp/bawan/backtest/engine.py
    startLine: 226
    endLine: 231
    digest: sha256:4c76b35224fc1f79fc2407a08f4b0371aab881c99a6b4becdf631778057379f9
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

Returns the timedelta from a trade's entry timestamp to its exit timestamp, using the portfolio's last bar as the exit time for still-open trades.