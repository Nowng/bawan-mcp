---
id: bawan.technical.service.require
type: requirement
ears: unwanted
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Guard against insufficient history or NaN tails
sources:
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 127
    endLine: 143
    digest: sha256:aa25becc5c01d57e6ea2733f48a94403c7d30b7948aab7cfcd426111eb32ac0d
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

IF the frame is empty or any required column is missing or NaN on the most recent bar, THEN THE TECHNICAL SERVICE SHALL raise a ValueError naming the ticker and the analysis label instead of analyzing incomplete data.