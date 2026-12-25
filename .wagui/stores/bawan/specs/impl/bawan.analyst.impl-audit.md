---
id: bawan.analyst.impl-audit
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Watchlist 法人覆蓋盤點腳本實作（bawan/analyst/audit.py）
sources:
  - path: bawan-mcp/bawan/analyst/audit.py
    startLine: 32
    endLine: 43
    digest: sha256:79b704827a80145a23d9a3cdfba4fd27e4679780e39d5de237f8448787087c13
    certainty: static
  - path: bawan-mcp/bawan/analyst/audit.py
    startLine: 53
    endLine: 115
    digest: sha256:e983ea8619f5cee6489246766259df850eeb0b7a374a8044d0cb7af762b743d0
    certainty: static
  - path: bawan-mcp/bawan/analyst/audit.py
    startLine: 118
    endLine: 137
    digest: sha256:8750c5269b5e587f435e59c37056129a6501ce410e07f9cff53f064681158b54
    certainty: static
  - path: bawan-mcp/bawan/analyst/audit.py
    startLine: 148
    endLine: 172
    digest: sha256:ad922f763f28c02fbacb6e9186b3925a778aecb9172d8fda32153182c05f2534
    certainty: static
  - path: bawan-mcp/bawan/analyst/audit.py
    startLine: 175
    endLine: 203
    digest: sha256:a5949f40e8cc4597a75375e925d76090ea3e0f58a65eb068dcc7e795947b1830
    certainty: static
edges:
  - type: satisfies
    to: bawan.analyst.coverage-audit
review:
  - at: 2026-12-24
    by: agent
    action: create
    note: Task 3 實作落地（commit 56c6900）：AuditRow（frozen dataclass：symbol/name/status
      hit|thin|miss/analyst_count/target_mean/eps/note）、collect_watchlist_symbols（watchlist
      檔排序去重、缺檔/缺表抛中文錯誤）、audit_symbols（逐檔 get_consensus；None→miss、覆蓋<5
      人→thin；例外→miss
      附註記）、format_audit_report（繁體中文彙總）、main（CLI：--watchlist/--json）。測試
      tests/analyst/test_audit.py 6 綠。
  - at: 2026-12-24
    by: sensei
    action: transition
    note: 用戶指示逐項 confirm（chat 2026-12-24）；pre-screen §5：5 段引用 digest 驗證通過、satisfies
      coverage-audit、test_audit 6 綠。
---

