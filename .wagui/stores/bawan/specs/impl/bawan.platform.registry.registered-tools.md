---
id: bawan.platform.registry.registered-tools
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Record registered tool tags and schemas
sources:
  - path: bawan-mcp/bawan/platform/registry.py
    startLine: 126
    endLine: 140
    digest: sha256:6f5e2d900025d794397f2b1a7ad6e8feffb6152c29498ceb258444bfa8520092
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

Dataclass recording what register_all_tools registered: each tool's source tags by name, and the set of tools that have an output schema (platform.structured).