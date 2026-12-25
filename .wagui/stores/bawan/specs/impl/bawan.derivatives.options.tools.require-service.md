---
id: bawan.derivatives.options.tools.require-service
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Require configured options service
sources:
  - path: bawan-mcp/bawan/derivatives/options/tools.py
    startLine: 53
    endLine: 56
    digest: sha256:dd921d67b77506415b2e73ac95c32353e28b1b4865f32c8dd165bb4147c2e27c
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

Returns the configured OptionsService and raises RuntimeError when configure(service) has not been called.