---
id: bawan.marketdata.company-quarterly-audit-variance
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Company Quarterly Audit Variance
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
    note: "P3e gap-fill mining: tool #6 of 13 (financials.py:44-45,
      /opendata/t187ap16_L)."
  - at: 2026-12-14
    by: sensei
    action: transition
    note: P3e gap-fill; verified digest financials.py:44-45; user authorization
      2026-12-14 "先補 13 個工具再接 P4".
  - at: 2026-12-14
    by: agent
    action: create
    note: "P3e gap-fill mining: tool #6 of 13 (financials.py:44-45,
      /opendata/t187ap16_L)."
  - at: 2026-12-14
    by: sensei
    action: transition
    note: P3e gap-fill; verified digest financials.py:44-45; user authorization
      2026-12-14 "先補 13 個工具再接 P4".
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN a caller requests the stocks whose audited/reviewed quarterly figures deviate from the quarterly forecast by ten percent or more (opendata t187ap16_L, simplified variant) by stock code, THE BAWAN SERVER SHALL fetch the dataset through the company tool factory and RETURN the record formatted as properties; IF no record exists for the requested code the factory SHALL return its no-data message. P3e gap-fill port: referenced by a ported prompt template but missing from the registered tool set. Source block: CompanyToolSpec table entry at financials.py:44-45.