---
id: bawan.evals.tool-surface.agent-trace.first-prompt
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Extract the transcript's first prompt
sources:
  - path: bawan-mcp/bawan/evals/tool_surface/agent_trace.py
    startLine: 152
    endLine: 157
    digest: sha256:783beeecfa7016a1f727a1df7251bdf88416ba64406abed6e97a3c15f2abaaa8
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

Returns the stripped text of the transcript's first user message, or an empty string when the transcript contains no user message.