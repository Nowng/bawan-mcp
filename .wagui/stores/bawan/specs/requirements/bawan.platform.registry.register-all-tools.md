---
id: bawan.platform.registry.register-all-tools
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Register all tool domains fail-fast
sources:
  - path: bawan-mcp/bawan/platform/registry.py
    startLine: 227
    endLine: 246
    digest: sha256:1f8789d2943b12bbfc0458ea777fa29f1735235ef5c95fd168efddc2e3420f3c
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

WHEN server assembly calls it, THE TOOL REGISTRY SHALL discover every tool-domain module, import it, and register its tools through a ToolRegistrar carrying the module's source tags, returning the RegisteredTools record; IF a module cannot be imported, lacks register_tools, or raises while registering, THEN it SHALL fail fast so the server never starts with silently missing tools.