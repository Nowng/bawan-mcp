---
id: bawan.backtest.types.regime-history-entry
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Define regime history entry payload
sources:
  - path: bawan-mcp/bawan/backtest/types.py
    startLine: 433
    endLine: 440
    digest: sha256:cf4689a5709210db273850a0de213bb00facbeacf34c960bf070cddf0795d006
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

Pydantic payload for one dated regime observation: date, regime id, and per-regime probabilities — the fitted model's real posterior when one exists, otherwise an honest one-hot vector that still sums to about 1.