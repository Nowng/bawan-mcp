---
id: bawan.platform.tool-decorators
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Report tool failures as localized MCP ToolError
sources:
  - path: bawan-mcp/bawan/platform/decorators.py
    startLine: 25
    endLine: 55
    digest: sha256:14792102eaff865126d0326e3855bf11a7318df013f556b02c7c376ebf78bc72
    certainty: static
  - path: bawan-mcp/bawan/platform/decorators.py
    startLine: 37
    endLine: 51
    digest: sha256:0b68a7a48b0661b4e3feb7a8924c33c8c2a146956dbe2721ebc97416567e496e
    certainty: static
edges: []
review:
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN applied to a tool function, THE BAWAN TOOL-ERROR DECORATOR SHALL keep the tool a plain sync function that FastMCP runs in a worker thread and make it report failures as an MCP ToolError carrying the localized query-failed message instead of a success-looking string or FastMCP's generic English text; IF the tool raises, THEN the decorator SHALL let a ToolError pass through unchanged, convert an InvalidArgument into a ToolError with its own message, and for any other exception log it (including the code argument when use_code_param is set) and raise a ToolError with the localized query-failed message.

Derives from twsemcp.toolkit.decorators.handle-api-errors, twsemcp.toolkit.decorators.wrapper