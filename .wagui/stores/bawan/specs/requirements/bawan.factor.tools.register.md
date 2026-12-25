---
id: bawan.factor.tools.register
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Register factor tools as read-only MCP tools
sources:
  - path: bawan-mcp/bawan/factor/tools.py
    startLine: 90
    endLine: 93
    digest: sha256:44680237b3cc6120e743188b4b4cfca72956306c471b48fceb0abeac35fb857c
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
---

WHEN the server assembly calls register with a registrar, THE FACTOR TOOL MODULE SHALL register each of the three factor tools on the MCP server with read-only annotations (read_only_hint true, destructive_hint false, idempotent_hint true).