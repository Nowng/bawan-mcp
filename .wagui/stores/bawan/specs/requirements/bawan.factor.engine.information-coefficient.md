---
id: bawan.factor.engine.information-coefficient
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Summarize IC mean, ICIR, t-stat, coverage
sources:
  - path: bawan-mcp/bawan/factor/engine.py
    startLine: 86
    endLine: 118
    digest: sha256:e725f364d7f437157a12dbc823a0463a084b28b0c3e6b7e897744c84cc85404c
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

WHEN IC statistics are requested for a factor and forward-returns pair, THE FACTOR ENGINE SHALL return the daily Spearman series with mean IC, sample standard deviation (ddof=1), ICIR, t-statistic, and coverage, and return None for ICIR and t-statistic whenever IC standard deviation is zero or no valid days exist.