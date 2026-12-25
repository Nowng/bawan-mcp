---
id: bawan.market-data.company.financials.get-sort-key
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Build a row sort key
sources:
  - path: bawan-mcp/bawan/market_data/company/financials.py
    startLine: 95
    endLine: 102
    digest: sha256:d0f075bc0df7c99e56f108373707f72061caccd395af0c1e2050256d07e51e7d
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

Builds the sort key for one profitability row: numeric fields are cast to float with empty, N/A, or unparseable values falling back to negative infinity, while text fields (company code/name) sort as strings.