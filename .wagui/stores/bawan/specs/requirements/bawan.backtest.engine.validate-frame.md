---
id: bawan.backtest.engine.validate-frame
type: requirement
ears: unwanted
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Validate backtest price frame
sources:
  - path: bawan-mcp/bawan/backtest/engine.py
    startLine: 98
    endLine: 115
    digest: sha256:0541481f6ef24c4fa8404f67e04c9104b8c2d80caaae5a2c345bc82d7812fc55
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

IF the price frame is None, empty, has fewer than two rows, or lacks a close/Close column, THEN THE BACKTEST ENGINE SHALL raise a ValueError; otherwise it SHALL return the frame's close price series.