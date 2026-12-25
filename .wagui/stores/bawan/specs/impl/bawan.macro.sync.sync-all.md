---
id: bawan.macro.sync.sync-all
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Sync all requested sources in order
sources:
  - path: bawan-mcp/bawan/macro/sync.py
    startLine: 240
    endLine: 244
    digest: sha256:e67cb7f42bf4f1c53a1875c177167492605f7e8fa64d6031ea5c27e9f7412209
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

Returns the list of per-source report dicts produced by syncing each requested source, or all seven default sources (cbc, securities, ndc, mol, bot, customs, stocks) when no source list is given.