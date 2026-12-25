---
id: bawan.macro.analytics.chg-n
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Compute an n-step percentage change
sources:
  - path: bawan-mcp/bawan/macro/analytics.py
    startLine: 90
    endLine: 94
    digest: sha256:4cdf162a993e1e929650b0b72b9fe0890705c25d25254474e510f0b9120aaf81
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

Computes the percentage change over the last n monthly steps, returning None when the series has fewer than n+1 points.