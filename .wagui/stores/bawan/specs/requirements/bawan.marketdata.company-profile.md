---
id: bawan.marketdata.company-profile
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Company Basic Profile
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
    note: "P3e gap-fill mining: 13 prompt-referenced tools missing from bawan;
      #8/#13 already covered by existing confirmed nodes
      (exright-day-trading-indices, otc-history); creating tool-level node for
      get_company_profile (basic_info.py:103-104). Digest rule verified against
      existing nodes."
  - at: 2026-12-14
    by: sensei
    action: transition
    note: 'P3e gap-fill: 13 prompt-referenced tools missing from bawan (user
      authorization 2026-12-14 "先補 13 個工具再接 P4"); #8/#13 already covered by
      existing confirmed nodes; this node cites basic_info.py:103-104 with
      verified digest.'
  - at: 2026-12-14
    by: agent
    action: create
    note: "P3e gap-fill mining: 13 prompt-referenced tools missing from bawan;
      #8/#13 already covered by existing confirmed nodes
      (exright-day-trading-indices, otc-history); creating tool-level node for
      get_company_profile (basic_info.py:103-104). Digest rule verified against
      existing nodes."
  - at: 2026-12-14
    by: sensei
    action: transition
    note: 'P3e gap-fill: 13 prompt-referenced tools missing from bawan (user
      authorization 2026-12-14 "先補 13 個工具再接 P4"); #8/#13 already covered by
      existing confirmed nodes; this node cites basic_info.py:103-104 with
      verified digest.'
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN a caller requests a listed company's basic profile by stock code (opendata t187ap03_L), THE BAWAN SERVER SHALL fetch the company basic-information dataset through the company tool factory and RETURN the record formatted as properties: industry category, chairman, general manager, establishment and listing dates, paid-in capital, address, website, and related fields; IF no record exists for the requested code the factory SHALL return its no-data message. This tool is one of the P3e gap-fill ports: it was referenced by ported prompt templates but missing from the server's registered tool set (P3d impl-map R1).