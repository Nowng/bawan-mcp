---
id: bawan.technical.resample-tools.require-service
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Fetch configured service or raise
sources:
  - path: bawan-mcp/bawan/technical/resample_tools.py
    startLine: 27
    endLine: 30
    digest: sha256:61188882d3b65f0e399d519ae29f24d58850a4bb25414ddb0cb1d9dde1d5a423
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

Returns the configured TechnicalService, raising RuntimeError when configure() has not been called.