---
id: bawan.derivatives.options.pricer.norm-pdf
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Compute the standard normal PDF
sources:
  - path: bawan-mcp/bawan/derivatives/options/pricer.py
    startLine: 45
    endLine: 47
    digest: sha256:146e8c0589b1571b5f066b05380cbc5d8ea3ebcb3fbcc7ac87174768afe5116a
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

Returns the standard normal probability density n(x).