---
id: bawan.macro.parsers.cbc.table-order
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.8
title: Order CBC structure keys by table number
sources:
  - path: bawan-mcp/bawan/macro/parsers/cbc.py
    startLine: 41
    endLine: 46
    digest: sha256:2172e4e69a84a47a1126ad115217df0351dc534f46573dd2246ec6b1dcbf80e3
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

Sorts the CBC payload's structure keys by their numeric TableN index so value columns follow the SDMX Cartesian order, raising ParseError when a key contains no digits.