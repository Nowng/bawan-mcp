---
id: bawan.macro.tools.macro-compare
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Compare multiple series on a common date axis
sources:
  - path: bawan-mcp/bawan/macro/tools.py
    startLine: 153
    endLine: 192
    digest: sha256:934c68cc74b0f3d25b91b0bfda6b00ea40d3438940c8c8df79e349ce06d58e86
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

WHEN a caller compares multiple series, THE SERIES COMPARE TOOL SHALL date-align the requested series into columns keyed source:code (with dimension suffixes when given), return rows sorted by date ending with a _columns marker row, and return an empty list when no series resolves.