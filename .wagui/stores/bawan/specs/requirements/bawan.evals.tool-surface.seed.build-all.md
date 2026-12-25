---
id: bawan.evals.tool-surface.seed.build-all
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Build every data-state database
sources:
  - path: bawan-mcp/bawan/evals/tool_surface/seed.py
    startLine: 158
    endLine: 161
    digest: sha256:10d98bef8c6dcbad760d6f8b0eceec3efc758097bc844485b2d234f0e4c5209c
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

WHEN a caller requests all data states under a directory, THE FIXTURE BUILDER SHALL create each state's database there and return a mapping of state name to database path.