---
id: bawan.macro.sync.decode
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Decode payloads with encoding fallback
sources:
  - path: bawan-mcp/bawan/macro/sync.py
    startLine: 97
    endLine: 105
    digest: sha256:c878a6ad65dd60f015be0023568a5665b1bcb91571480f3e0373848c829ff29e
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

Decodes a fetched payload for parsing: str passes through unchanged, bytes are tried against utf-8-sig, utf-8, big5, then cp950 in order, and an undecodable payload raises ParseError.