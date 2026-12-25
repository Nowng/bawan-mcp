---
id: bawan.research-loop.service.row-to-finding
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.8
title: Map finding row to JSON-friendly dict
sources:
  - path: bawan-mcp/bawan/research_loop/service.py
    startLine: 53
    endLine: 56
    digest: sha256:b2786e1ee1f871d616ac6af6ac6e10594bcd9409edb2ff4433e714476c23e885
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

Converts a research-finding database row mapping into a plain dict with an ISO-8601 string created_at timestamp so tool results stay JSON-friendly.