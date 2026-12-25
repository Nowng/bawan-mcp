---
id: bawan.backtest-service.optimize-strategy
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Optimize strategy parameters over a grid
sources:
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 213
    endLine: 238
    digest: sha256:eacde9aa1e17fff6f58d3f222794ca6bfab4ade0005a3eea04928b1b626205d5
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

WHEN optimize_strategy is called, THE BACKTESTING SERVICE SHALL resolve the date range with a 730-day default lookback, generate the parameter grid for the chosen optimization level, and return the top-N optimized parameters for the chosen metric.