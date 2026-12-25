---
id: bawan.technical-talib-tools.register
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Register indicator tools as read-only
sources:
  - path: bawan-mcp/bawan/technical/talib_tools.py
    startLine: 459
    endLine: 462
    digest: sha256:1800c5bbabc3d84d55b1ebf7ba0851f6654ce9b2e4b8bdc61d89b3369057e2f2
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

Registers technical_indicator_info and technical_compute_indicator on the given ToolRegistrar under their function names with read-only annotations.