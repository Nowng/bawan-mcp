---
id: bawan.macro.analytics.blk
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Wrap a sentiment series in a block
sources:
  - path: bawan-mcp/bawan/macro/analytics.py
    startLine: 618
    endLine: 621
    digest: sha256:5f06ffb17b8ee649717d46be05ad3a44622d2152c2d3f8b889f29709a0212ba6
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

Wraps a sentiment series in a {label, date, value} block carrying any extra keyword fields, returning None when the series is empty.