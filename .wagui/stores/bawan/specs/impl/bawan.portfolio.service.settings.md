---
id: bawan.portfolio.service.settings
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Expose the portfolio settings
sources:
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 112
    endLine: 113
    digest: sha256:4ba73d2bf516087743d05fbe1337ec779422d0522e1267c1ce1a0e863981f277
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

Returns the portfolio settings the service was constructed with.