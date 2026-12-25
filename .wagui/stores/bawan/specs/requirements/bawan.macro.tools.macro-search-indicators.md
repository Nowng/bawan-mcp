---
id: bawan.macro.tools.macro-search-indicators
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Search the indicator catalog by keyword
sources:
  - path: bawan-mcp/bawan/macro/tools.py
    startLine: 74
    endLine: 87
    digest: sha256:4236c43dd411cc1c5d68bcaf1d386f1462dc84776faa1d504d1e492a69339397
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

WHEN a caller searches the indicator catalog by keyword, THE INDICATOR SEARCH TOOL SHALL run FTS5 full-text search with a CJK LIKE fallback and return up to limit (default 20) indicator rows with id, source, code, name, unit, frequency, and observation date range.