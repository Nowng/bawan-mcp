---
id: bawan.portfolio.service.init
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Initialize the portfolio service
sources:
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 98
    endLine: 109
    digest: sha256:6ea3cafe8b93d311bd460970be5f21c0619c81ca72f0713e47c5f5f1a17a358a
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

Stores the database engine, market-data source, portfolio settings (defaulting to the configured settings), a session factory, and the lazy schema-creation flag with its asyncio lock.