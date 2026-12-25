---
id: bawan.macro.sync.main
type: requirement
ears: event
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Run the macro sync CLI
sources:
  - path: bawan-mcp/bawan/macro/sync.py
    startLine: 247
    endLine: 257
    digest: sha256:fa35e0424db70425fd677a3268aed17925efaf1d38d9d89e3099467143ec855d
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

WHEN invoked from the command line, THE MACRO SYNC CLI SHALL parse --db (default: the resolved cache path) and repeatable --source options restricted to the seven known sources, sync the selected sources, print one report line per source, and exit 0.