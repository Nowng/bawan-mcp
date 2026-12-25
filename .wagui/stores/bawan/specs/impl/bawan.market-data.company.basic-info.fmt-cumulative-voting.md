---
id: bawan.market-data.company.basic-info.fmt-cumulative-voting
type: impl-note
ears: null
status: confirmed
nature: presentation
origin: explicit
confidence: 0.9
title: Format a cumulative voting record line
sources:
  - path: bawan-mcp/bawan/market_data/company/basic_info.py
    startLine: 81
    endLine: 86
    digest: sha256:e9c1398a77dbdfdf06d25135e82872527e7cc482456367e7941ac4d6d367d8b4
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

Formats one director/supervisor election record as a bullet line with company name, code, and election method, appending the shareholders' meeting date when present.