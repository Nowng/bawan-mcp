---
id: bawan.macro.analytics.leg-spec
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Normalize a derive leg specification
sources:
  - path: bawan-mcp/bawan/macro/analytics.py
    startLine: 760
    endLine: 775
    digest: sha256:4b83e6710f0e659260270f8d21fdd0314eb5d21297ca8a1f207fe4df864fe5ea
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

Normalizes a derive leg dict into (source, code, dims tuple, label), resolving tool-based legs through the tool-leg registry (raising ValueError for unknown tool legs) or reading source/code/dims directly with Table1–Table4 dimension keys.