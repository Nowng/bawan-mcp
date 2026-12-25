---
id: bawan.platform.registry.resource
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Pass resource registration through to FastMCP
sources:
  - path: bawan-mcp/bawan/platform/registry.py
    startLine: 192
    endLine: 194
    digest: sha256:07c11942dc1f3853513d9e54ff96b3a334bfe409afc92239eb99cd519b490b39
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

Passes resource registration through to the underlying FastMCP instance unchanged (R4 passthrough used by portfolio tools_journal/tools).