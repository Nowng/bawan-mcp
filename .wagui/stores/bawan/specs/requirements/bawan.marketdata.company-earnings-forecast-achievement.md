---
id: bawan.marketdata.company-earnings-forecast-achievement
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Company Earnings Forecast Achievement
sources:
  - path: bawan-mcp/bawan/market_data/company/financials.py
    startLine: 41
    endLine: 43
    digest: sha256:4f9e63c88500838dc53296f6b450f3cbd6446a10291f81522e81bb8855b8573d
    certainty: static
edges: []
review:
  - at: 2026-12-14
    by: agent
    action: create
    note: "P3e gap-fill mining: tool #7 of 13 (financials.py:42-43,
      /opendata/t187ap15_L)."
  - at: 2026-12-14
    by: sensei
    action: transition
    note: P3e gap-fill; verified digest financials.py:42-43; user authorization
      2026-12-14 "先補 13 個工具再接 P4".
  - at: 2026-12-14
    by: agent
    action: create
    note: "P3e gap-fill mining: tool #7 of 13 (financials.py:42-43,
      /opendata/t187ap15_L)."
  - at: 2026-12-14
    by: sensei
    action: transition
    note: P3e gap-fill; verified digest financials.py:42-43; user authorization
      2026-12-14 "先補 13 個工具再接 P4".
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN a caller requests a listed company's quarterly comprehensive-earnings forecast achievement status (opendata t187ap15_L, simplified variant) by stock code, THE BAWAN SERVER SHALL fetch the dataset through the company tool factory and RETURN the record formatted as properties; IF no record exists for the requested code the factory SHALL return its no-data message. P3e gap-fill port: referenced by a ported prompt template but missing from the registered tool set. Source block: CompanyToolSpec table entry at financials.py:42-43.