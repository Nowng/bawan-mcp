---
id: bawan.macro.tools.register-tools
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Register the 15 macro-cache tools on the server
sources:
  - path: bawan-mcp/bawan/macro/tools.py
    startLine: 30
    endLine: 345
    digest: sha256:81b4948e2edf43011dd8f4eaee75de36a7f62f073b4356a108d7b867c1d25365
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

WHEN the macro domain is registered on the FastMCP server, THE MACRO TOOL REGISTRATION SHALL register the 15 macro-cache tools with API-error handling and a SQLite cache path resolved at registration time (BAWAN_MACRO_DB environment variable, else macro.db under the bawan-mcp root); the optional client argument stays unused because every tool reads the local cache, never a live API.