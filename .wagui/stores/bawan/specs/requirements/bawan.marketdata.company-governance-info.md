---
id: bawan.marketdata.company-governance-info
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Company Governance Information
sources:
  - path: bawan-mcp/bawan/market_data/company/esg.py
    startLine: 61
    endLine: 155
    digest: sha256:4edb543283226ef4672d27eaebdef237a737478d6523c77521862af0c642939c
    certainty: static
edges: []
review:
  - at: 2026-12-14
    by: agent
    action: create
    note: "P3e gap-fill mining: tool #4 of 13 (esg.py:10-11,
      /opendata/t187ap46_L_9)."
  - at: 2026-12-14
    by: sensei
    action: transition
    note: P3e gap-fill; verified digest esg.py:10-11; user authorization 2026-12-14
      "先補 13 個工具再接 P4".
  - at: 2026-12-14
    by: agent
    action: create
    note: "P3e gap-fill mining: tool #4 of 13 (esg.py:10-11,
      /opendata/t187ap46_L_9)."
  - at: 2026-12-14
    by: sensei
    action: transition
    note: P3e gap-fill; verified digest esg.py:10-11; user authorization 2026-12-14
      "先補 13 個工具再接 P4".
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN a caller requests a listed company's corporate-governance information by stock code (opendata t187ap46_L_9), THE BAWAN SERVER SHALL fetch the governance dataset through the company tool factory and RETURN the record formatted as properties; IF no record exists for the requested code the factory SHALL return its no-data message. P3e gap-fill port: referenced by a ported prompt template but missing from the registered tool set. Source block: CompanyToolSpec table entry at esg.py:10-11.