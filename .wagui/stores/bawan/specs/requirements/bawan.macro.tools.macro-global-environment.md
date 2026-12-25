---
id: bawan.macro.tools.macro-global-environment
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Report the global macro environment
sources:
  - path: bawan-mcp/bawan/macro/tools.py
    startLine: 308
    endLine: 318
    digest: sha256:03b6b66e1493c17a1a7f173cdbd39b8af63a91f380dd00d8a72e723c6ab18fa8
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

WHEN a caller requests the global environment, THE GLOBAL ENVIRONMENT TOOL SHALL return US/EU GDP, CPI, and export year-over-year figures, the TW-US rate differential (Fed midpoint minus discount rate), USD/TWD momentum, and spread-widening or weakening-global-demand flags.