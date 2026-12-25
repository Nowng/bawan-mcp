---
id: bawan.backtest.reporting.drawdown-series
type: requirement
ears: ubiquitous
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Compute the equity-curve drawdown series
sources:
  - path: bawan-mcp/bawan/backtest/reporting.py
    startLine: 64
    endLine: 70
    digest: sha256:aa8c91495be61fc7d50999cd0d9589634b279655206cc6f5fb9a4376543ba5c2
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

THE REPORT GENERATOR SHALL compute the drawdown series as the equity curve divided by its running peak minus one, yielding zero at new peaks and negative values elsewhere — never positive.