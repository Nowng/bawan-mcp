---
id: bawan.backtest.reporting.check-label
type: requirement
ears: unwanted
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Validate filename label parts
sources:
  - path: bawan-mcp/bawan/backtest/reporting.py
    startLine: 202
    endLine: 208
    digest: sha256:3b8084d725529d3670b79220d11881c5d96673eacfb9cdf3fe1502bb2160597a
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

IF a strategy or symbol label is not a non-empty string or contains path separators or ‘..’, THEN THE REPORT GENERATOR SHALL raise a ValueError rejecting the label.