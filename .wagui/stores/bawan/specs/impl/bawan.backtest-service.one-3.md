---
id: bawan.backtest-service.one-3
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.7
title: Backtest one symbol on its capital slice
sources:
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 492
    endLine: 500
    digest: sha256:906a9a8949145a5d4e876477efad7c621f67e6d10d391d45df7e39a7f54bfddd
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

Runs the shared single-symbol backtest for one portfolio member with the per-symbol capital slice inside the independent portfolio path.