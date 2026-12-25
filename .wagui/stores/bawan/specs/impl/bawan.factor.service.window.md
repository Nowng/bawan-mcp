---
id: bawan.factor.service.window
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Report the panel date window
sources:
  - path: bawan-mcp/bawan/factor/service.py
    startLine: 95
    endLine: 99
    digest: sha256:e22a545a6ff76be0749294d375cd616622572cc924190da16f5171371acd8a45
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

Returns the panel’s date range as a start/end dict of YYYY-MM-DD strings.