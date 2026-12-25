---
id: bawan.macro.twei-merge.analytics-tools-batch
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: twei merge — 8 analytics tools
  (business_cycle/export_momentum/term_structure/credit_conditions/market_valuation/market_sentiment/global_environment/derive)
sources:
  - path: bawan-mcp/bawan/macro/tools.py
    startLine: 30
    endLine: 345
    digest: sha256:81b4948e2edf43011dd8f4eaee75de36a7f62f073b4356a108d7b867c1d25365
    certainty: static
  - path: bawan-mcp/bawan/macro/analytics.py
    startLine: 24
    endLine: 28
    digest: sha256:d0a8bec3c3e9ad3e2728da676acf7d6ea8366c8f69889224f0c2aa2ec43e61c8
    certainty: static
edges: []
review:
  - at: 2026-12-17
    by: agent
    action: create
    note: "twei merge spec gate (plan Task 1): 8 analytics tools; server layer
      rewritten fastmcp, analytics logic ported verbatim. Plan
      bawan/2026-12-17-bawan-twei-merge-plan.md §2-§3."
  - at: 2026-12-17
    by: sensei
    action: transition
    note: User confirmed at spec gate (m14700). Proceeding to plan Task 2.
  - at: 2026-12-17
    by: agent
    action: create
    note: "twei merge spec gate (plan Task 1): 8 analytics tools; server layer
      rewritten fastmcp, analytics logic ported verbatim. Plan
      bawan/2026-12-17-bawan-twei-merge-plan.md §2-§3."
  - at: 2026-12-17
    by: sensei
    action: transition
    note: User confirmed at spec gate (m14700). Proceeding to plan Task 2.
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN 客戶端呼叫 8 支分析工具 THEN 系統 SHALL 回傳結構化證據＋signals 旗標（景氣相位 expansion/peak_risk/recovery/contraction、出口動能、利率曲線倒挂、信用擴張/過熱、估值歷史百分位、情緒量價背離、全球環境/臺美利差），而非買賣建議；derive 支援 legs（查詢結果或既有分析工具序列）之 yoy/mom/pct_rank/zscore/spread/ratio/composite 運算（composite 需 weights，可加 threshold 穿越偵測）。