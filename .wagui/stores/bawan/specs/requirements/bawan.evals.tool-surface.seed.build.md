---
id: bawan.evals.tool-surface.seed.build
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Build one data-state database offline
sources:
  - path: bawan-mcp/bawan/evals/tool_surface/seed.py
    startLine: 136
    endLine: 155
    digest: sha256:f7b5df89d5e05b26cceb938ef79a3fec87abeac7fccd95128956f2856795c705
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

WHEN a caller requests a data-state database at a path, THE FIXTURE BUILDER SHALL create the engine, ensure every domain schema, populate rows and services for non-empty states, and return the path. IF the requested state is unknown, THEN it raises ValueError.