---
id: bawan.backtest.types.combined-portfolio-backtest-result
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Define combined portfolio result payload
sources:
  - path: bawan-mcp/bawan/backtest/types.py
    startLine: 387
    endLine: 395
    digest: sha256:b71c2324de95df505d7486664b9a0e0f9660df751a6a65f5ef3809ff0c739830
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

Pydantic payload for backtest_portfolio(mode="combined"); symbols whose fetch or signal generation raised are listed in failed and excluded from the joint simulation, which still runs over the survivors.