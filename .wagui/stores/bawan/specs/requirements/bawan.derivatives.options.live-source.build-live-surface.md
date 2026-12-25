---
id: bawan.derivatives.options.live-source.build-live-surface
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Build the live IV surface with provenance
sources:
  - path: bawan-mcp/bawan/derivatives/options/live_source.py
    startLine: 328
    endLine: 396
    digest: sha256:04ccc5f0d20ea360003e0091e7fd1d07365aee75dcc69015464fa4cdfe713a92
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

WHEN building the live IV surface, THE OPTIONS LIVE SOURCE SHALL fetch TXO settlements for the resolved contract month, resolve the futures price F in the order explicit argument, TAIFEX settlement, then put-call parity, delegate computation to OptionsService.iv_surface, and attach a provenance block; it raises RuntimeError when no rows are returned or F cannot be resolved.