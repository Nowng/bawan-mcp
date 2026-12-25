---
id: bawan.macro.analytics.result
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Assemble a standard analytics result
sources:
  - path: bawan-mcp/bawan/macro/analytics.py
    startLine: 123
    endLine: 124
    digest: sha256:cbe761a1ac041fc4c6fda0e8c391321dc5dc97dc10cc862fa12bd05ead23b8c2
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

Assembles the standard analytics envelope: as_of, signals, and errors plus any caller-supplied keyword fields.