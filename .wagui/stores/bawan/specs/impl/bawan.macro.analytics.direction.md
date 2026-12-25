---
id: bawan.macro.analytics.direction
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Classify a 3-month trend direction
sources:
  - path: bawan-mcp/bawan/macro/analytics.py
    startLine: 106
    endLine: 115
    digest: sha256:2e66872f82a853e0b1a29761db4f397d56f7996de5f8ae70261bf209effd55fe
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

Classifies the trend over the last 3 monthly steps as rising, falling, or flat (strictly monotonic up or down, otherwise flat), returning None when fewer than 4 points are available.