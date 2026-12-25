---
id: bawan.macro.queries.search-indicators
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Search indicators via FTS5 with LIKE fallback
sources:
  - path: bawan-mcp/bawan/macro/queries.py
    startLine: 23
    endLine: 45
    digest: sha256:2afd1315a528a68efe830a9fb082ce65630148846a1caa800b621ced128e06a4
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

WHEN a non-empty query is searched, THE MACRO QUERY LAYER SHALL match indicators through FTS5 over name, code, and source ordered by rank, and fall back to LIKE substring matching when FTS5 fails or returns no rows so CJK substrings the default tokenizer cannot split are still found; an empty query returns an empty list.