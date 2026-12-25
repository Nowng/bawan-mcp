---
id: bawan.macro.sync.fetch-source
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Download all payloads for one source
sources:
  - path: bawan-mcp/bawan/macro/sync.py
    startLine: 181
    endLine: 208
    digest: sha256:4cbc8f4e4c0af1a441aedd07ee9c18169dbd9851f71ab37fcfe722d9878f32b6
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

WHEN a source is fetched, THE MACRO SYNC SHALL download all of its payloads — for CBC, every dataset in the local catalog with TLS verification disabled solely because cpx.cbc.gov.tw serves an incomplete cert chain — and raise on hard failure or an unknown source name.