---
id: bawan.analyst.coverage-audit
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Watchlist analyst-coverage audit script
sources:
  - path: bawan-mcp/docs/superpowers/plans/2026-12-24-analyst-consensus.md
    startLine: 1
    endLine: 308
    digest: sha256:a823903b1665ff91f5aed3263bb84432ecac46cd99ca44cf70066b1698a89894
    certainty: static
edges: []
review:
  - at: 2026-12-24
    by: agent
    action: create
    note: "User-requested (m00158): 盘点 watchlist 哪些标的有法人共识覆盖、哪些没有。"
  - at: 2026-12-24
    by: agent
    action: edit
    note: 引用 digest 刷新（plan 更新為整檔引用 1-308）。
  - at: 2026-12-24
    by: sensei
    action: transition
    note: 用戶指示逐項 confirm（chat 2026-12-24）；pre-screen §2：需求與實作一致（audit_symbols
      None→miss、<5 人→thin）、測試綠、引用驗證通過。
  - at: 2026-12-24
    by: agent
    action: create
    note: "User-requested (m00158): 盘点 watchlist 哪些标的有法人共识覆盖、哪些没有。"
  - at: 2026-12-24
    by: agent
    action: edit
    note: 引用 digest 刷新（plan 更新為整檔引用 1-308）。
  - at: 2026-12-24
    by: sensei
    action: transition
    note: 用戶指示逐項 confirm（chat 2026-12-24）；pre-screen §2：需求與實作一致（audit_symbols
      None→miss、<5 人→thin）、測試綠、引用驗證通過。
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN the watchlist coverage audit is run (python -m bawan.analyst.audit), THE AUDIT SCRIPT SHALL classify each symbol as hit (Yahoo analyst coverage at or above the threshold), thin (below threshold), or miss (no Yahoo coverage), and print a Traditional-Chinese report with per-symbol EPS estimates, target price, rating, and aggregate coverage statistics.