---
id: bawan.macro.twei-merge.storage-sync
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: twei merge — SQLite 三層快取與 per-source 同步隔離
sources:
  - path: bawan-mcp/bawan/macro/db.py
    startLine: 92
    endLine: 100
    digest: sha256:91baa545d915b189d7f69e8b75a032b00c139a18b6598697c7dca3c1bf873571
    certainty: static
  - path: bawan-mcp/bawan/macro/sync.py
    startLine: 91
    endLine: 96
    digest: sha256:7c2fae642921993e9c7a84569188880a0a8f394d92ea1d9b002e0bec4e2511ca
    certainty: static
  - path: bawan-mcp/bawan/macro/normalize.py
    startLine: 20
    endLine: 23
    digest: sha256:546cd43dcad06701bcd92f7c0041a5684590ed0d81504f5478b1f74a90c3813c
    certainty: static
edges: []
review:
  - at: 2026-12-17
    by: agent
    action: create
    note: "twei merge spec gate (plan Task 1 + Task 5): storage/sync layer ported
      verbatim (import prefix change only); 580MB DB not in git — fresh sync
      verifies merged behavior."
  - at: 2026-12-17
    by: sensei
    action: transition
    note: User confirmed at spec gate (m14700). Proceeding to plan Task 2.
  - at: 2026-12-17
    by: agent
    action: edit
    note: "Rename ruling m15163: tool names in spec body updated to macro_ prefix
      (macro_sync etc.)."
---

WHEN 執行 bawan_twei_sync（或 CLI python -m bawan.macro.sync）THEN 系統 SHALL 將 7 官方來源（CBC 央行 API、NDC 國發會、主計處、金管會、財政部、集保、期交所/上市上櫃統計）擷取、正規化並寫入本地 SQLite（三層：raw payload／indicators／obs），任何單一來源失敗不影響其他來源；DB 路徑改由 env BAWAN_MACRO_DB 設定（不再硬編碼 repo 內 twei.db）；合併後以空 DB 全新 sync 與凍存 twei.db 抽樣比對驗證等價（用戶決定④）。