---
id: bawan.marketdata.tpex-etf
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: TPEx ETF Specifications
sources:
  - path: bawan-mcp/bawan/sources/tpex/etf.py
    startLine: 75
    endLine: 87
    digest: sha256:f4dae9b4e289426fc821cf960fb1ddd912bd6f3a1c528a0ddec65e9656366173
    certainty: static
  - path: bawan-mcp/bawan/sources/tpex/etf.py
    startLine: 63
    endLine: 72
    digest: sha256:80907f9289eb83d493bab71bca50053cd536c3c1449cff053400bf02b5a4c556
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

WHEN a caller asks for one ETF's detail, THE ETF SOURCE SHALL POST TPEx's ETF/detail endpoint and RETURN its specification tables in TPEx's order as (field, value) sections with HTML stripped, leaving out the PCF link table and empty tables; it raises UpstreamFormatError when a table is not a single row matching its fields; WHEN a caller lists the TPEx-listed ETFs of a type (domestic, foreign or bond), THE ETF SOURCE SHALL POST TPEx's ETF/list endpoint and RETURN the ETFs' codes, names and listing dates in TPEx's order ([] when no table is served).

Derives from twsemcp.sources.tpex.etf.tpex-etf-detail, twsemcp.sources.tpex.etf.tpex-etfs