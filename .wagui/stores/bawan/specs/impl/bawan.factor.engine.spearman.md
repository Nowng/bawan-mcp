---
id: bawan.factor.engine.spearman
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Compute single-day Spearman correlation
sources:
  - path: bawan-mcp/bawan/factor/engine.py
    startLine: 56
    endLine: 64
    digest: sha256:89ccf9cda2bd67d8ad154a3b58871b83ff9950ef650a94a6d2410b6ee666bdef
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

Returns the Pearson correlation of the two cross-sections' ranks as the single-day Spearman coefficient, or None when either side has fewer than two observations or zero rank variance.