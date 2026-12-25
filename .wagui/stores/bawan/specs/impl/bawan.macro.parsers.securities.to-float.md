---
id: bawan.macro.parsers.securities.to-float
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Convert comma-grouped string to float
sources:
  - path: bawan-mcp/bawan/macro/parsers/securities.py
    startLine: 30
    endLine: 36
    digest: sha256:0a35e631578caf442a4fcc66734587b9f3322fc888e288386c0008a2f96d76b5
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

Converts a string with optional thousands separators to a float by stripping commas, returning None for empty or unparseable input.