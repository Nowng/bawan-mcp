---
id: bawan.platform.registry.tool
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Accept bare, keyword, and named tool forms
sources:
  - path: bawan-mcp/bawan/platform/registry.py
    startLine: 187
    endLine: 190
    digest: sha256:65bc9b8f16901c154fa600898ebbec3a9155573cbc0aa6a7da51aa14c6acddfd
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

Dispatches mcp.tool usage: a bare callable is registered immediately, while a name or keyword form returns a decorator that registers the wrapped function with the same defaults.