---
id: bawan.technical-talib-tools.configure
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Inject the price-history source
sources:
  - path: bawan-mcp/bawan/technical/talib_tools.py
    startLine: 66
    endLine: 69
    digest: sha256:b1c6c50168bd04f17ab4083f54693e07d04ecc666073ebd9e7c4bc0e0b60329a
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

Stores the supplied PriceHistorySource as the module-level price-history seam used by the indicator tools, mirroring the TechnicalService injection seam.