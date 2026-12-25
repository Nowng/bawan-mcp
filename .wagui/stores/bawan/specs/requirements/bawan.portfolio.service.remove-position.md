---
id: bawan.portfolio.service.remove-position
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Remove shares from a position
sources:
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 204
    endLine: 229
    digest: sha256:de556610721919a1721185848b4eea44306e27291c26b9b73d094fce841d2f26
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

WHEN a caller removes shares from a position, THE PORTFOLIO SERVICE SHALL lock the portfolio, remove the requested share count (all shares when omitted), delete the position row when it becomes empty or upsert the remainder, and raise ValueError when the position does not exist.