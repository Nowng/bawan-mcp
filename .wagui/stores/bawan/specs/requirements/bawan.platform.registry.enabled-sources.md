---
id: bawan.platform.registry.enabled-sources
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Resolve the deployment's served source set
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

WHEN a deployment configures source visibility, THE TOOL REGISTRY SHALL serve the include list (comma-separated tags; empty means every known source) minus the exclude list; IF a name is unknown or nothing remains served, THEN it SHALL raise ValueError rather than silently hiding tools.