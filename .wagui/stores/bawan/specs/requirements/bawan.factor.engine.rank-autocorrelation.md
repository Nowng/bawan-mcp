---
id: bawan.factor.engine.rank-autocorrelation
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Measure cross-sectional rank autocorrelation
sources:
  - path: bawan-mcp/bawan/factor/engine.py
    startLine: 175
    endLine: 200
    digest: sha256:8b2cffe53ed6e17401205b7ca859c821e94f9e3638f48ecf89984ee47abcdbd1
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

WHEN rank autocorrelation is requested, THE FACTOR ENGINE SHALL validate that periods is a positive integer and the panel is non-empty, correlate cross-sectional ranks t periods apart against t - periods periods earlier over dates with at least two comparable non-NaN names and nonzero variance, and return the mean of those per-period correlations, or None when no period is comparable.