---
id: bawan.macro.normalize.iso
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Format validated date parts as ISO string
sources:
  - path: bawan-mcp/bawan/macro/normalize.py
    startLine: 29
    endLine: 35
    digest: sha256:08a278f01d344840a2a44e358c196aefc9886d7dd9a87f30575b09b056f8b53b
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

Defaults month and day to 1 when absent, converts the year via the ROC rule, and returns a zero-padded YYYY-MM-DD string; raises ValueError when month or day is out of range.