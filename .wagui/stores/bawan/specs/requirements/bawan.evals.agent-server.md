---
id: bawan.evals.agent-server
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Agent Server
sources:
  - path: bawan-mcp/bawan/evals/tool_surface/agent_server.py
    startLine: 39
    endLine: 66
    digest: sha256:8675d6ad213b6b38e65c24a57729af0b6e7ae9ed242bee5ef3c710ec16bcccaf
    certainty: static
  - path: bawan-mcp/bawan/evals/tool_surface/agent_server.py
    startLine: 29
    endLine: 36
    digest: sha256:433fae5639f138867763200ac63250a80a3d674502671582ea8d601d75cb3cb0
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

WHEN Claude Code starts the agent server for a subagent, THE AGENT SERVER SHALL read the current case from the pointer file, resolve $TMPDIR, clear every inherited environment variable, seed a fresh SQLite database for the case's data state in a scratch directory, chdir outside the repository, and replace itself with the Bawan stdio server via execve; WHEN the Bawan server is launched for an eval case, THE AGENT SERVER SHALL give it an environment containing only PATH, HOME, a DATABASE_URL pointing at the seeded case SQLite database, and CACHE_SQLITE_PATH pointing at the case's cache database.

Derives from maverick.evals.tool-surface.agent-server.main, maverick.evals.tool-surface.agent-server.server-env