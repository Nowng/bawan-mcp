---
id: bawan.portfolio.optimizer.ensure-scipy-linkage-methods
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Restore scipy linkage-methods constant
sources:
  - path: bawan-mcp/bawan/portfolio/optimizer.py
    startLine: 42
    endLine: 61
    digest: sha256:74b86e059c7f88623a3f7901393182b201a905ed3b44c3ff3a3a000d3b96bc70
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

Restores the pre-scipy-1.18 scipy.cluster.hierarchy._LINKAGE_METHODS mapping when scipy removed it, so HRPOpt.optimize() can validate linkage_method on both scipy version lines; a no-op on scipy < 1.18.