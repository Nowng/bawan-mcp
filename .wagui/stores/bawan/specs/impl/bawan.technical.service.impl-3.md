---
id: bawan.technical.service.impl-3
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Run the stochastic analysis implementation
sources:
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 295
    endLine: 298
    digest: sha256:9a40577501513036a186088cd497bfe4f16cdba63e9c231d3d75ff59df85d3fd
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

Fetches the prepared stochastic frame, guards Close, stoch_k, and stoch_d on the most recent bar, and returns analyze_stochastic's result.