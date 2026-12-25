---
id: bawan.backtest.engine.format-date
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Format frame date as YYYY-MM-DD
sources:
  - path: bawan-mcp/bawan/backtest/engine.py
    startLine: 118
    endLine: 122
    digest: sha256:9bcbf8560f6f7c494823eb8b1d7754962d4405c0764b955f488c41813fb56f5e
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

Formats a frame index timestamp as a YYYY-MM-DD string, raising ValueError when the value is null/NaT.