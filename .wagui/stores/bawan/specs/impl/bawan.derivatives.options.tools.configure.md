---
id: bawan.derivatives.options.tools.configure
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Wire module-level options service and TAIFEX client
sources:
  - path: bawan-mcp/bawan/derivatives/options/tools.py
    startLine: 39
    endLine: 50
    digest: sha256:cc7fa6119b10b5ca2f96dd18ecd5c1ace4445c7996dd201b42fcdc53443488ea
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

Stores the module-level OptionsService and optional TAIFEX client that the options tools call through; the live-fetch wrapper degrades to put-call parity for the underlying price when no client is supplied.