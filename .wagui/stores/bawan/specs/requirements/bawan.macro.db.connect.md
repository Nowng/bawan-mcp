---
id: bawan.macro.db.connect
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Open the macro database and ensure its schema
sources:
  - path: bawan-mcp/bawan/macro/db.py
    startLine: 92
    endLine: 98
    digest: sha256:692c5f6400d825a51b9ee13a19efe92874ff84001dcdcdfcf252dde91d602a4b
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

WHEN a caller opens the macro database at a given path, THE MACRO DATABASE SHALL enable foreign keys, create the full storage schema if it does not already exist, and return a connection with row-factory mapping.