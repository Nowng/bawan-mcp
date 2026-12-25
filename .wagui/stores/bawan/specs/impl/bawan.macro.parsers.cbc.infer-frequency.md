---
id: bawan.macro.parsers.cbc.infer-frequency
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Infer CBC series frequency from code
sources:
  - path: bawan-mcp/bawan/macro/parsers/cbc.py
    startLine: 33
    endLine: 38
    digest: sha256:2a16cf810f912d0c7d379438bd732a4582af5d3b123f6fd0111d8d3083dca023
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

Returns the first period letter (M, D, Q, or Y) embedded in a CBC dataset code as the series frequency, or None when the code carries no frequency character.