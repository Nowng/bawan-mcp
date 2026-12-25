---
id: bawan.macro.queries.get-observations
type: requirement
ears: event
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Fetch indicator observations with filters
sources:
  - path: bawan-mcp/bawan/macro/queries.py
    startLine: 56
    endLine: 80
    digest: sha256:bc2f8219322bef90d9a4026a2e10ab720fb1042b1e0c743b3e31bee88c9cde67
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
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN observations are requested for an indicator, THE MACRO QUERY LAYER SHALL return date, dimension, value, and raw rows ordered by date, applying optional inclusive start and end bounds, constraining only the dimension slots that are not None (None acts as a wildcard), and capping results at the row limit (default 1000).