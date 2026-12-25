---
id: bawan.derivatives.options.pricer.to-date
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Coerce a date input to a date object
sources:
  - path: bawan-mcp/bawan/derivatives/options/pricer.py
    startLine: 54
    endLine: 57
    digest: sha256:c93a5f042117472b488609b2ceb25376f06fdaf1b9e1331854038e51aef4a3d1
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

Returns the value as a date, passing date objects through and parsing ISO strings via date.fromisoformat.