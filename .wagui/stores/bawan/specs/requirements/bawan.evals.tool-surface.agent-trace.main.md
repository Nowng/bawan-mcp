---
id: bawan.evals.tool-surface.agent-trace.main
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Build an eval trace from a subagent transcript
sources:
  - path: bawan-mcp/bawan/evals/tool_surface/agent_trace.py
    startLine: 160
    endLine: 193
    digest: sha256:cd170a283e567636ff59fa3d248c5c3b2680c73a8f7dea5c4a140f9e8699c1cd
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

WHEN invoked with a transcript, cases file, case id, and run directory, THE AGENT TRACE SHALL exit 2 if the transcript's first prompt does not match the case query, otherwise build the trace, write it to <run>/traces/<case-id>.json, and return 1 when non-bawan or research tools were called, else 0.