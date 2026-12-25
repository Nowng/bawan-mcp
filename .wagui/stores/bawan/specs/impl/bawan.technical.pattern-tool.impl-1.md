---
id: bawan.technical.pattern-tool.impl-1
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: K 線型態實作：detect＋工具壳
sources:
  - path: bawan-mcp/bawan/technical/patterns.py
    startLine: 307
    endLine: 336
    digest: sha256:371def4cd79e70a3bdb11c00809088dd3d7ed4c6e69b527e48d386180224dbe7
    certainty: static
  - path: bawan-mcp/bawan/technical/ta_tools.py
    startLine: 122
    endLine: 171
    digest: sha256:618e22dc6bb0c7443d5eb284139e31db9be81e236033c8ad4843b009deadf3aa
    certainty: static
edges:
  - type: related_to
    to: bawan.technical.pattern-tool
review:
  - at: 2026-12-24
    by: agent
    action: create
    note: P1 roadmap Task 2 impl-note（edges 回 requirement）
  - at: 2026-12-24
    by: sensei
    action: transition
    note: 使用者 review ok（m02133）：實作位置 citation verified。
---

