---
id: bawan.platform.registry.register
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Inject defaults and record each tool
sources:
  - path: bawan-mcp/bawan/platform/registry.py
    startLine: 160
    endLine: 209
    digest: sha256:c934659064a677d17bc469654f452f2b37f9c3237f2027ce229a8bab04ea4c88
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

Applies the server-wide defaults before delegating to mcp.tool: str-returning tools get output_schema=None, read-only annotations and the module's source tags are injected unless the tool supplied its own, a custom name is forwarded when given, and the RegisteredTools collector records each tool's final tags and structured flag.