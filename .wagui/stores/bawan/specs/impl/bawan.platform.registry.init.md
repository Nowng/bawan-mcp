---
id: bawan.platform.registry.init
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Initialize the tool registrar
sources:
  - path: bawan-mcp/bawan/platform/registry.py
    startLine: 144
    endLine: 157
    digest: sha256:903a06795c82cde505949d440505ff2672caf0938f9d8c147fd9bbc634364207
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

Stores the FastMCP instance, the registering module's source tags, and an optional RegisteredTools collector for later registration calls.