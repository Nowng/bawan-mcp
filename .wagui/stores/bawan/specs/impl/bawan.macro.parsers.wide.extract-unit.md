---
id: bawan.macro.parsers.wide.extract-unit
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Extract trailing parenthesized unit from column name
sources:
  - path: bawan-mcp/bawan/macro/parsers/wide.py
    startLine: 27
    endLine: 29
    digest: sha256:c147b089278c22e0b5a9e2cbe90a21a9abbc1289338a9d668220c3ef2d4363a4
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

Returns the stripped text inside the trailing full- or half-width parentheses of a column name (e.g. "失業率（百分比）" -> "百分比"), or None when no such fragment exists.