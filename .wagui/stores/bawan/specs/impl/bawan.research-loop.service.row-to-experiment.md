---
id: bawan.research-loop.service.row-to-experiment
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.8
title: Map experiment row to JSON-friendly dict
sources:
  - path: bawan-mcp/bawan/research_loop/service.py
    startLine: 46
    endLine: 50
    digest: sha256:ea454ea0ad55346da8ac02f54556a47cb584e2efaf4b14479da8ddd89f52196b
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

Converts a research-experiment database row mapping into a plain dict with ISO-8601 string timestamps for created_at and updated_at so tool results stay JSON-friendly.