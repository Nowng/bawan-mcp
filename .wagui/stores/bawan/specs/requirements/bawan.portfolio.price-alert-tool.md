---
id: bawan.portfolio.price-alert-tool
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: 價格警示規則管理＋扫描工具（price_alert_check）
sources:
  - path: bawan-mcp/docs/superpowers/plans/2026-12-24-p2-roadmap.md
    startLine: 237
    endLine: 279
    digest: sha256:f18861df3804c4bbb62b6cfe183794952ba310e52cb8e13da164f6e037543ecb
    certainty: static
  - path: bawan-mcp/docs/superpowers/plans/2026-12-24-p2-roadmap.md
    startLine: 280
    endLine: 325
    digest: sha256:5998b29be5a0ca493d28b0a20226af94fa601adc26dfbec031814c3f1ad4c914
    certainty: static
  - path: bawan-mcp/docs/design/2026-12-24-p2-roadmap-design.md
    startLine: 83
    endLine: 101
    digest: sha256:4704d5179cc24a1e4a507ce234c3abd476c07058f3186d2ae5890299b0ee4bf1
    certainty: static
edges: []
review:
  - at: 2026-12-24
    by: agent
    action: create
    note: P2 roadmap Task 3+4（commits d11f749＋9aa2a6a）requirement node；設計
      §價格警示。偏離決定（使用者核准 m02354）：規則即 universe（無獨立 watchlist）、scheduler 共享單例
      get_scheduler_service()。
  - at: 2026-12-24
    by: agent
    action: edit
    note: digest 重算。
  - at: 2026-12-24
    by: human
    action: transition
    note: 使用者裁示 confirm all（P2 Task 3+4 requirement；偏離決定已核准）。
  - at: 2026-12-24
    by: agent
    action: create
    note: P2 roadmap Task 3+4（commits d11f749＋9aa2a6a）requirement node；設計
      §價格警示。偏離決定（使用者核准 m02354）：規則即 universe（無獨立 watchlist）、scheduler 共享單例
      get_scheduler_service()。
  - at: 2026-12-24
    by: agent
    action: edit
    note: digest 重算。
  - at: 2026-12-24
    by: human
    action: transition
    note: 使用者裁示 confirm all（P2 Task 3+4 requirement；偏離決定已核准）。
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

