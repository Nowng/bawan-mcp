---
id: bawan.backtest-service.monte-carlo-simulation
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Run Monte Carlo simulation over trade results
sources:
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 242
    endLine: 273
    digest: sha256:7f9b219f7e3b43d18e381b687eea04b199ac6fcf4e33f890dfa1b793cfa5ee8c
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

WHEN monte_carlo_simulation is called, THE BACKTESTING SERVICE SHALL run the base single-symbol backtest over a 365-day default lookback and return a Monte Carlo simulation of num_simulations resamplings over the resulting trades.