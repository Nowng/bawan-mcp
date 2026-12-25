---
id: bawan.macro.analytics.err
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Describe a leg's missing-data error
sources:
  - path: bawan-mcp/bawan/macro/analytics.py
    startLine: 97
    endLine: 103
    digest: sha256:8a8c2ce8979b473a8fb6fe79cc3ce3a05ba40dc812133262795a2b3ff783c9c0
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

Returns a human-readable error string when a fetched leg has no data — either the indicator is not found or it carries no numeric observations — and None otherwise.