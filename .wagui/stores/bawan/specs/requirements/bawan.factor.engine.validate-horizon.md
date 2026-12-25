---
id: bawan.factor.engine.validate-horizon
type: requirement
ears: unwanted
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Reject non-positive integer horizons
sources:
  - path: bawan-mcp/bawan/factor/engine.py
    startLine: 34
    endLine: 36
    digest: sha256:7deca93dd4d50546fdb32d5ce7578ff59705b66dd21b7d73cb4159b65b89710a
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

IF horizon is not an integer, is a bool, or is less than 1, THEN THE FACTOR ENGINE SHALL raise a ValueError stating that horizon must be a positive int.