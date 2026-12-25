---
id: bawan.macro.tools.macro-get-series
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Fetch cached observations for one indicator
sources:
  - path: bawan-mcp/bawan/macro/tools.py
    startLine: 117
    endLine: 149
    digest: sha256:ddab77627a00f7c0f733f41c1d0f2e953eb0371de4a616f9baaa53adfde931f4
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

WHEN a caller requests observations for one indicator, THE SERIES TOOL SHALL return cached observation rows within the optional inclusive YYYY-MM-DD date bounds, applying dimension filters (Table1–Table4) and the row limit (default 1000), and return an empty list when the indicator is missing or the supplied dimensions match none.