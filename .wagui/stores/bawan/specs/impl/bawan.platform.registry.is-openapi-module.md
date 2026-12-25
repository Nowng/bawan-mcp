---
id: bawan.platform.registry.is-openapi-module
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Detect OpenAPI pass-through modules
sources:
  - path: bawan-mcp/bawan/platform/registry.py
    startLine: 219
    endLine: 220
    digest: sha256:69e00efc918cb0a71c10b5aca0790b262f49e30081d0d2c51d5c67d950b197b7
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

Returns whether a module path is, or lives under, one of the OpenAPI pass-through packages listed in OPENAPI_PACKAGES.