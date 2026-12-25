---
id: bawan.derivatives-options-service.as-positive-float
type: requirement
ears: unwanted
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Validate strictly positive numeric inputs
sources:
  - path: bawan-mcp/bawan/derivatives/options/service.py
    startLine: 41
    endLine: 50
    digest: sha256:a82ee6d47412d2eef5b1c7c9aa622a9c37e340d42c2a21774fd0fec1226b078b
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

IF a price input is a bool, non-numeric, non-finite, or not strictly positive, THEN THE OPTIONS SERVICE SHALL raise a ValueError naming the offending field.