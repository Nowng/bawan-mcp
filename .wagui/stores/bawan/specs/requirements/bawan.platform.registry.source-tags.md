---
id: bawan.platform.registry.source-tags
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Resolve a tool module's source tags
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
  - at: 2026-12-24
    by: agent
    action: note
    note: 'P1 roadmap Task 3（commit 0cf3527，2026-12-24）：SOURCE_TAGS 新增條目
      "bawan.briefing":
      frozenset({"twse","tpex","tdcc","mops"})——post_market_briefing
      编排层直接引用四大法人/信用资料源（裁示2）。本 node 本体未改，仅记录影响。'
  - at: 2026-12-24
    by: agent
    action: edit
    note: 修正 citation 行號：Task 4（commit 65a1654）在 SOURCE_TAGS 插入條目後，source_tags() 函式由
      :81-86 移至 :95-102；重算 digest。EARS 本體未變。
---

WHEN asked for a tool module's data sources, THE TOOL REGISTRY SHALL return the tag set of the longest matching prefix in SOURCE_TAGS; IF the module has no entry, THEN it SHALL raise LookupError so the module must declare which source(s) its tools read.