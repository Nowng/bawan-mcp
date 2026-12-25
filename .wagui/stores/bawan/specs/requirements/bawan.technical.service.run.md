---
id: bawan.technical.service.run
type: requirement
ears: unwanted
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Apply the analysis timeout to coroutines
sources:
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 180
    endLine: 192
    digest: sha256:3c7132011931c9f9fe83c92eb092befd894255c158d2fe3dc779dddbe26df854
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

IF the wrapped analysis coroutine exceeds settings.analysis_timeout_seconds, THEN THE TECHNICAL SERVICE SHALL raise a ValueError with the standard timeout message instead of the raw TimeoutError.