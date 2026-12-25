---
id: bawan.analyst.source-tag
type: requirement
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: bawan.analyst tagged under new yahoo source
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
    note: 設計 D5：show_only_sources 是獨立 bucket；macro 工具總數斷言 264→265。
  - at: 2026-12-24
    by: agent
    action: note
    note: 計數修正：原註「macro 工具總數斷言 264→265」不精確——branch 上既有 drift 使實際基線為 266（264
      斷言早已過時），本次新增 1 工具後修正為 266→267（tests/macro/test_tools_registration.py）。既有
      drift 與本次變更無關（stash 比對確認）。
  - at: 2026-12-24
    by: agent
    action: edit
    note: 引用 digest 刷新（plan 更新為整檔引用 1-308）。
  - at: 2026-12-24
    by: sensei
    action: transition
    note: 用戶指示逐項 confirm（chat 2026-12-24）；pre-screen §3：與 registry 慣例一致（factor 空 tag
      先例）、連動測試修正且全綠。
  - at: 2026-12-24
    by: agent
    action: create
    note: 設計 D5：show_only_sources 是獨立 bucket；macro 工具總數斷言 264→265。
  - at: 2026-12-24
    by: agent
    action: note
    note: 計數修正：原註「macro 工具總數斷言 264→265」不精確——branch 上既有 drift 使實際基線為 266（264
      斷言早已過時），本次新增 1 工具後修正為 266→267（tests/macro/test_tools_registration.py）。既有
      drift 與本次變更無關（stash 比對確認）。
  - at: 2026-12-24
    by: agent
    action: edit
    note: 引用 digest 刷新（plan 更新為整檔引用 1-308）。
  - at: 2026-12-24
    by: sensei
    action: transition
    note: 用戶指示逐項 confirm（chat 2026-12-24）；pre-screen §3：與 registry 慣例一致（factor 空 tag
      先例）、連動測試修正且全綠。
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

THE PLATFORM REGISTRY SHALL register bawan.analyst under a new "yahoo" source tag so that show_only_sources filtering treats Yahoo Finance as an independent source bucket distinct from TWSE/TPEx.