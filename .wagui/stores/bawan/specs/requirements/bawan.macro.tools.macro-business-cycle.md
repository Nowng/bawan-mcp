---
id: bawan.macro.tools.macro-business-cycle
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Build the cross-source business-cycle dashboard
sources:
  - path: bawan-mcp/bawan/macro/tools.py
    startLine: 215
    endLine: 229
    digest: sha256:67e3c061cb763e40a368dfc94866eff6e14106ef45d0f9023ce4e97c930072d9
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

WHEN a caller requests the business-cycle dashboard, THE BUSINESS CYCLE TOOL SHALL combine NDC signal, score, and leading/coincident/lagging indicators with cross-source CBC context (rates, GNP, prices, employment) and return a phase interpretation (expansion, peak_risk, recovery, contraction) with signals flags as structured evidence, not investment advice.