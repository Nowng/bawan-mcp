---
id: bawan.backtest-service.run
type: requirement
ears: unwanted
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Apply analysis timeout as clear ValueError
sources:
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 103
    endLine: 115
    digest: sha256:008f5f91bb85c82c4ce9885eff58a8ed311bc3f62cf0193a021b71a5ae936c40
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

IF a backtest analysis exceeds settings.analysis_timeout_seconds, THEN THE BACKTESTING SERVICE SHALL raise a ValueError with a timeout message instead of letting asyncio.TimeoutError escape.