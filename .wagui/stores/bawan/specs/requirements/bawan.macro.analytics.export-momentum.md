---
id: bawan.macro.analytics.export-momentum
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Build the export-momentum dashboard
sources:
  - path: bawan-mcp/bawan/macro/analytics.py
    startLine: 238
    endLine: 298
    digest: sha256:3b031aa25a0397061adbbf3f809ba5568b5d8b6498ab5e2f1939e493b90cbedf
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

WHEN a caller requests export momentum, THE EXPORT-MOMENTUM DASHBOARD SHALL compute year-over-year growth, 3-month rolling-sum year-over-year, all-time-high flags, and a 3-month year-over-year trend (improving, deteriorating, or flat) for export value, import value, and trade balance from the customs store, emitting record-high, expanding, and fading heuristic signals as documented. Missing indicators land in errors rather than aborting the dashboard.