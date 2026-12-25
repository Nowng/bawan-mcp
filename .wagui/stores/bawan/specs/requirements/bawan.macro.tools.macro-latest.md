---
id: bawan.macro.tools.macro-latest
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Return latest observations per indicator
sources:
  - path: bawan-mcp/bawan/macro/tools.py
    startLine: 196
    endLine: 209
    digest: sha256:3fd951d199b027f4858f1cd926784dbdb831833e6c30dc74c83b778194165b87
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

WHEN a caller requests the latest observations, THE LATEST VALUES TOOL SHALL return each indicator's most recent observation from the cache, optionally restricted to one source, up to the row limit (default 50).