---
id: bawan.macro.twei-merge.query-tools-batch
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: twei merge — 7 query tools
  (sync/sync_status/search/describe/get_series/compare/latest)
sources:
  - path: bawan-mcp/bawan/macro/tools.py
    startLine: 30
    endLine: 345
    digest: sha256:81b4948e2edf43011dd8f4eaee75de36a7f62f073b4356a108d7b867c1d25365
    certainty: static
  - path: bawan-mcp/bawan/macro/queries.py
    startLine: 16
    endLine: 22
    digest: sha256:bd3682313fc77635fb5f50700d4f7f21c5e88ceb19e0c442bca148871724ec1c
    certainty: static
edges: []
review:
  - at: 2026-12-17
    by: agent
    action: create
    note: "twei merge spec gate (plan Task 1): 7 query tools ported to bawan/macro/
      per user rulings m14535 (naming B+twei_ infix, placement bawan/macro/).
      Plan bawan/2026-12-17-bawan-twei-merge-plan.md."
  - at: 2026-12-17
    by: sensei
    action: transition
    note: "User confirmed at spec gate (m14700): 「確認。開始往下進行」. Proceeding to plan
      Task 2 (core port)."
  - at: 2026-12-17
    by: agent
    action: edit
    note: "Rename ruling m15163: tool names in spec body updated to macro_ prefix."
  - at: 2026-12-17
    by: agent
    action: create
    note: "twei merge spec gate (plan Task 1): 7 query tools ported to bawan/macro/
      per user rulings m14535 (naming B+twei_ infix, placement bawan/macro/).
      Plan bawan/2026-12-17-bawan-twei-merge-plan.md."
  - at: 2026-12-17
    by: sensei
    action: transition
    note: "User confirmed at spec gate (m14700): 「確認。開始往下進行」. Proceeding to plan
      Task 2 (core port)."
  - at: 2026-12-17
    by: agent
    action: edit
    note: "Rename ruling m15163: tool names in spec body updated to macro_ prefix."
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN 客戶端呼叫 bawan macro 網域查詢工具（bawan_twei_sync、bawan_twei_sync_status、bawan_search_indicators、bawan_describe_indicator、bawan_twei_get_series、bawan_twei_compare、bawan_twei_latest）THEN 系統 SHALL 透過本地 SQLite 快取提供：指標目錄搜尋（FTS5＋CJK LIKE 備援）、維度指定序列擷取、多序列日期對齊（pandas）、最新一期速查；同步採 per-source 隔離，單一來源失敗不影響其他來源。