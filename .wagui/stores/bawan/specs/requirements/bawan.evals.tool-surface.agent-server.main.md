---
id: bawan.evals.tool-surface.agent-server.main
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Bootstrap sanitized eval agent server
sources:
  - path: bawan-mcp/bawan/evals/tool_surface/agent_server.py
    startLine: 37
    endLine: 62
    digest: sha256:2f88e31c51c245d5d188b530d853b909209693db6c2bc277e712d8ea0999af4a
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

WHEN started for an eval subagent, THE EVAL AGENT SERVER SHALL read the case pointer file, seed a fresh SQLite database for the case's data state in a scratch directory under $TMPDIR, clear every inherited environment variable except PATH and HOME, and replace itself with the bawan stdio server process.