---
id: bawan.derivatives-options-service.coerce-rate
type: requirement
ears: unwanted
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Coerce risk-free rate with 1.75% default
sources:
  - path: bawan-mcp/bawan/derivatives/options/service.py
    startLine: 222
    endLine: 231
    digest: sha256:bdf6d15620fb92c7cac91d2c76a059d2e48fcb59104769032a169329c4f78b73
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

IF the supplied risk-free rate is a bool, non-numeric, or non-finite, THEN THE OPTIONS SERVICE SHALL raise ValueError; a None rate defaults to 1.75% while finite zero or negative rates are accepted.