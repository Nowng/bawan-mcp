---
id: bawan.macro.parsers.cbc.dataset-code
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Derive dataset code from CBC filename
sources:
  - path: bawan-mcp/bawan/macro/parsers/cbc.py
    startLine: 28
    endLine: 30
    digest: sha256:362cb6e0b2bac2c7ca7f17d596da09b3fcb07e2dad412a9221b378ebe178d85e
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

Strips the file extension and surrounding whitespace from a CBC dataset filename to yield the dataset code (e.g. 'EF03M01.px' becomes 'EF03M01').