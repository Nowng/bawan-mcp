---
id: bawan.evals.seed
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Eval Case Database Seed
sources:
  - path: bawan-mcp/bawan/evals/tool_surface/seed.py
    startLine: 158
    endLine: 161
    digest: sha256:10d98bef8c6dcbad760d6f8b0eceec3efc758097bc844485b2d234f0e4c5209c
    certainty: static
  - path: bawan-mcp/bawan/evals/tool_surface/seed.py
    startLine: 136
    endLine: 155
    digest: sha256:f7b5df89d5e05b26cceb938ef79a3fec87abeac7fccd95128956f2856795c705
    certainty: static
edges: []
review:
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-23
    by: agent
    action: note
    note: "2026-12-23: seed.py ported to bawan-mcp/bawan/evals/tool_surface/seed.py
      (commit 7882d94, verbatim per p4-porting-contract §1 + enumerated import
      adaptations; offline build_all test passed). Sources remapped from deleted
      maverick-mcp tree to the ported file with +3-line header shift; ranges
      verified content-identical. Precondition for legacy-tree deletion (user
      approval 2026-12-23)."
---

WHEN given a directory, THE SEEDER SHALL create it if missing and build each data state's database as <state>.db inside it, RETURNING the mapping of state name to database path; WHEN given a data state name and a file path, THE SEEDER SHALL reject unknown states, create the SQLite engine, ensure every domain's schema, write the fixture rows and service data for any state other than empty, dispose the engine even on failure, and RETURN the path.

Derives from maverick.evals.tool-surface.seed.build-all, maverick.evals.tool-surface.seed.build