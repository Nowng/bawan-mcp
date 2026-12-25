---
id: bawan.technical.resample-tools.configure
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Wire the module-level technical service
sources:
  - path: bawan-mcp/bawan/technical/resample_tools.py
    startLine: 21
    endLine: 24
    digest: sha256:723d9fd75999f3989701063c10beb279f594e63cfb59dac2d384529131cbe8aa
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

Stores the given TechnicalService in the module-level service seam that every resample tool function calls through.