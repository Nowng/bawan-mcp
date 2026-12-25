---
id: bawan.derivatives.options.live-source.nth-weekday
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Return the nth weekday of a month
sources:
  - path: bawan-mcp/bawan/derivatives/options/live_source.py
    startLine: 62
    endLine: 72
    digest: sha256:ce115ff43b42fcc4d6841b3cdf8a7fed86a02396becfecfed3a1b8f3b57dd97d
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

Returns the nth occurrence of the given weekday within the specified year and month; raises ValueError when the month contains fewer than n such days.