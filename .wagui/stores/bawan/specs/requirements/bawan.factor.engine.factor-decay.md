---
id: bawan.factor.engine.factor-decay
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Measure IC decay across horizons
sources:
  - path: bawan-mcp/bawan/factor/engine.py
    startLine: 160
    endLine: 172
    digest: sha256:fddac8c14f4ee16997d9f23b34a0d592d6c7acf140d0e47fe87ddc59b6cdc7c1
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

WHEN factor decay is requested for a list of horizons, THE FACTOR ENGINE SHALL reject an empty factor panel, then for each validated horizon compute forward returns and IC statistics and return the per-horizon ic_mean and icir.