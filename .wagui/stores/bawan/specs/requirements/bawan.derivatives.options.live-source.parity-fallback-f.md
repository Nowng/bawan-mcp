---
id: bawan.derivatives.options.live-source.parity-fallback-f
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Fallback futures price via put-call parity median
sources:
  - path: bawan-mcp/bawan/derivatives/options/live_source.py
    startLine: 274
    endLine: 325
    digest: sha256:43498edbb028b12bf170c4365b48ee53e4dde9bc4a1c716a237d705e948d9444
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

WHEN resolving the underlying futures price F from TXO rows, THE OPTIONS LIVE SOURCE SHALL compute the median of K + (C − P) / e^(−rT) across matched call/put pairs grouped by (strike, expiry), discounting each group by its own time to expiry, and return None when no complete pair is available.