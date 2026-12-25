---
id: bawan.backtest-service.run-single-backtest
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Run the shared single-symbol backtest path
sources:
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 128
    endLine: 158
    digest: sha256:95524e4171efe07e46a97a6b677d4f005a2ee51f93d3d7fba67b5ce3d137de85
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

WHEN a single-symbol, single-strategy backtest is requested, THE BACKTESTING SERVICE SHALL fetch the frame, generate signals with merged default parameters, and run the pure engine with settings adjusted to the requested initial capital.