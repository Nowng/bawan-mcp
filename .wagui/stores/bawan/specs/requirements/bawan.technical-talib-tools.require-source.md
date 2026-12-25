---
id: bawan.technical-talib-tools.require-source
type: requirement
ears: unwanted
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Require a configured price-history source
sources:
  - path: bawan-mcp/bawan/technical/talib_tools.py
    startLine: 72
    endLine: 75
    digest: sha256:b967e65e5e2760760daacfc6f118df12560eb154759b98592c79859036a77468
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

IF no price-history source has been injected via configure(), THEN THE TA-LIB INDICATOR ENGINE SHALL raise a RuntimeError telling the caller to inject one, instead of attempting to compute indicators.