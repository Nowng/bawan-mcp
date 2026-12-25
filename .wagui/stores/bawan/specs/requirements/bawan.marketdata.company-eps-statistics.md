---
id: bawan.marketdata.company-eps-statistics
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Company Industry EPS Statistics
sources:
  - path: bawan-mcp/bawan/market_data/company/basic_info.py
    startLine: 73
    endLine: 78
    digest: sha256:3d787d4fbf9f4f806554d6b45a1e5ca81ffaeb9846361adc3bfcf24cb83b4a0e
    certainty: static
edges: []
review:
  - at: 2026-12-14
    by: agent
    action: create
    note: "P3e gap-fill mining: tool #2 of 13 prompt-referenced tools missing from
      bawan (basic_info.py:107-108, /opendata/t187ap14_L)."
  - at: 2026-12-14
    by: sensei
    action: transition
    note: P3e gap-fill; verified digest basic_info.py:107-108; user authorization
      2026-12-14 "先補 13 個工具再接 P4".
  - at: 2026-12-14
    by: agent
    action: create
    note: "P3e gap-fill mining: tool #2 of 13 prompt-referenced tools missing from
      bawan (basic_info.py:107-108, /opendata/t187ap14_L)."
  - at: 2026-12-14
    by: sensei
    action: transition
    note: P3e gap-fill; verified digest basic_info.py:107-108; user authorization
      2026-12-14 "先補 13 個工具再接 P4".
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN a caller requests per-industry EPS statistics by stock code (opendata t187ap14_L), THE BAWAN SERVER SHALL fetch the industry EPS statistics dataset through the company tool factory and RETURN the record formatted as properties; IF no record exists for the requested code the factory SHALL return its no-data message. P3e gap-fill port: referenced by a ported prompt template but missing from the registered tool set. No predecessor spec node exists in the TWSE store; the source block is the CompanyToolSpec table entry at basic_info.py:107-108.