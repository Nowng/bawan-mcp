---
id: bawan.platform.structured-output
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Return text plus structured content
sources:
  - path: bawan-mcp/bawan/platform/structured.py
    startLine: 30
    endLine: 35
    digest: sha256:a628b12cd81115e9110a7e8bc7d13dbbd7d2bbfe31de2998b25b67349a6172b0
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
---

WHEN a tool has a structured result, THE STRUCTURED-REPLY BUILDER SHALL return a ToolResult that keeps the human-readable text as its content and carries the result's JSON serialization as structuredContent.

Derives from twsemcp.toolkit.structured.structured-reply