---
id: bawan.marketdata.mops-financial-statements
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch a MOPS financial statement
sources:
  - path: bawan-mcp/bawan/sources/mops/financial_statements.py
    startLine: 67
    endLine: 98
    digest: sha256:40fcfb108b80058dbb679a451926f6e6e37494ce16552086196146dc1ef7b058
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

WHEN a caller requests a company's income, balance-sheet or cash-flow statement for a ROC year and season (or the latest quarter), THE BAWAN SERVER SHALL POST the matching MOPS t164sb03/t164sb04/t164sb05 endpoint and RETURN the parsed statement — columns as the published flattened titles after 會計項目, one line per report row — or None when MOPS has none; a missing 會計項目 column or a row that does not match the titles raises UpstreamFormatError.

Derives from twsemcp.sources.mops.financial-statements.financial-statement