---
id: bawan.platform.registry.show-only-sources
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Hide tools whose sources are not served
sources:
  - path: bawan-mcp/bawan/platform/registry.py
    startLine: 105
    endLine: 123
    digest: sha256:c1ee17c840f9330767de160783671906932287297837df4bb3e39b546cdd87e4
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

WHEN a deployment serves only a subset of sources, THE TOOL REGISTRY SHALL hide every tool that reads a source outside that subset (calling a hidden tool then fails as an unknown tool) while keeping prompts that have at least one served source; untagged components are left alone and the call is a no-op when nothing is hidden.