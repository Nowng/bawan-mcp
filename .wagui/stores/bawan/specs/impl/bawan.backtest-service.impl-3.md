---
id: bawan.backtest-service.impl-3
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Implement the monte_carlo_simulation body
sources:
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 253
    endLine: 271
    digest: sha256:390d44a9078d82ab4e9c80083b1d2c96341d5148fc3644481d0062e6a17d74ad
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

Implements monte_carlo_simulation: merges the period parameter overrides, runs the shared single-symbol backtest with the service's initial capital, and passes the trade list to analysis.monte_carlo_simulation.