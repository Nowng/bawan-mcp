---
id: bawan.research.providers.finmind.is-healthy
type: requirement
ears: state
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Report health only with token, no disable
sources:
  - path: bawan-mcp/bawan/research/providers/finmind.py
    startLine: 76
    endLine: 78
    digest: sha256:a4791f258866d383b7d8ec9accf0686fc2ee5e5fb4288634b8f486f12bb2b3c9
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

WHILE the API token is non-empty and no failure-disable is in effect, THE FINMIND PROVIDER SHALL report itself healthy; a blank token or failure-disable makes it unhealthy.