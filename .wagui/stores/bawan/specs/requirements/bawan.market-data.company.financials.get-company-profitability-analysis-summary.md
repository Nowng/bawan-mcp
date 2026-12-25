---
id: bawan.market-data.company.financials.get-company-profitability-analysis-summary
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Query the profitability-analysis summary
sources:
  - path: bawan-mcp/bawan/market_data/company/financials.py
    startLine: 75
    endLine: 126
    digest: sha256:8a014e57c1697760df5d8363abf2b617e15a72eead1873a0c08d3b8a7a5c8942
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

WHEN a caller queries the profitability-analysis summary, THE PROFITABILITY-ANALYSIS TOOL SHALL fetch the t187ap17_L all-company dataset, sort it by the requested field (short name or full column; default 稅後純益率(%), descending) with empty, N/A, or unparseable values ordered last, paginate within the 100-row cap, and RETURN a formatted Chinese report of revenue and margin figures; IF the dataset is empty or the page is past the end, THEN it SHALL return the corresponding not-found or out-of-range message.