---
id: bawan.platform.registry.names
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Parse and validate source name lists
sources:
  - path: bawan-mcp/bawan/platform/registry.py
    startLine: 95
    endLine: 102
    digest: sha256:8c2dc870fbd088ad4191f870541f838f0f3857b2678518566fee4940c2bad501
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
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

Parses a comma-separated list of source names into a lowercased set, raising ValueError if any name is not a known entry in SOURCES, so a typo hides no tools silently.