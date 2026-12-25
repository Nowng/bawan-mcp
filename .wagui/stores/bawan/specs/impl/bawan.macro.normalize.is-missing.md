---
id: bawan.macro.normalize.is-missing
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Detect missing-value markers
sources:
  - path: bawan-mcp/bawan/macro/normalize.py
    startLine: 20
    endLine: 21
    digest: sha256:2291d2cca8c794c65815c7e162a7ea82c8acdffe18792f9e28b0bdcaf4ca1d60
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

Returns True when the input is None or, stripped, matches one of the TW government-data missing markers (empty string, dash, ellipsis, n.a., etc.).