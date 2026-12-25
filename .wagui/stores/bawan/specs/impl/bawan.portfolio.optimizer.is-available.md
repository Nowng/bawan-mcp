---
id: bawan.portfolio.optimizer.is-available
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Probe portfolio extra availability
sources:
  - path: bawan-mcp/bawan/portfolio/optimizer.py
    startLine: 28
    endLine: 30
    digest: sha256:915f0c0e32f894f1082f9c73174f32f680b48746f3eaa0b4de49a3f24f779fb6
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

Returns True when the pypfopt package is importable, so tool registration can skip portfolio_optimize when the extra is absent.