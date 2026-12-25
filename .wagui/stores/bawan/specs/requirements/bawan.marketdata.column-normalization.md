---
id: bawan.marketdata.column-normalization
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Column Normalization
sources:
  - path: bawan-mcp/bawan/sources/columns.py
    startLine: 33
    endLine: 48
    digest: sha256:e70f40100c7bfb6385f042d0d645d3832a6636e1065278205709111406757d93
    certainty: static
  - path: bawan-mcp/bawan/sources/columns.py
    startLine: 9
    endLine: 30
    digest: sha256:88b79732db1e1cafcbd5d7d8237c3d0f5f17ebf25d67285bba5a74037b824012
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
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN a gateway needs specific columns of a reply, THE BAWAN SERVER SHALL find each required column by its published name instead of its position, so added or reordered columns keep working and a rename fails loudly; IF a required column is missing, THEN it SHALL raise UpstreamFormatError listing the missing names; WHEN a TWSE reply lists grouped columns, THE BAWAN SERVER SHALL prefix each field name with its group title (e.g. "融券/前日餘額"), keeping the bare name for untitled groups, and SHALL raise UpstreamFormatError when the group spans do not cover every field.

Derives from twsemcp.sources.columns.column-index, twsemcp.sources.columns.qualified-fields