---
id: bawan.macro.parsers.cbc.parse-cbc
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Parse Central Bank Cartesian payload into series
sources:
  - path: bawan-mcp/bawan/macro/parsers/cbc.py
    startLine: 49
    endLine: 98
    digest: sha256:249aa142155e570bbddeb31b6cb75e7d2c55f4afde8b2cf47cbbb13b593e5862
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

WHEN given a Central Bank of China JSON payload, THE CBC PARSER SHALL expand the Cartesian product of its structure-table labels into dimensioned observations — validating that every dataSets row has 1 + product-of-tables columns, capping tables at four dimensions, and raising ParseError on missing keys, malformed rows, or unparseable periods.