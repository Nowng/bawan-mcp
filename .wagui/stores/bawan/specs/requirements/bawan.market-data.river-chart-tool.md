---
id: bawan.market-data.river-chart-tool
type: requirement
ears: state
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: 本益比河流圖工具（get_pe_river_chart）
sources:
  - path: bawan-mcp/docs/superpowers/plans/2026-12-24-p2-roadmap.md
    startLine: 134
    endLine: 182
    digest: sha256:ee3eb730330adb64242962bb066f357ad16164b446f8a431997a07ffec83d1f7
    certainty: static
  - path: bawan-mcp/docs/design/2026-12-24-p2-roadmap-design.md
    startLine: 62
    endLine: 71
    digest: sha256:4b49f55f0fd7f6c2af8b44617c2a8d6a5c2863d48a0ccfa3ca24bc3229bde5c2
    certainty: static
edges: []
review:
  - at: 2026-12-24
    by: agent
    action: create
    note: P2 roadmap Task 1（commit 53f8d98）requirement node；設計 §1a：以自身歷史 EPS×PE band
      繪河流圖判斷現在相 Relative 贵/便宜。id 以 market-data（regex 不許底線）。
  - at: 2026-12-24
    by: agent
    action: edit
    note: digest 重算（node computeDigest 為準；先前 sed 版含尾換行差異）。
  - at: 2026-12-24
    by: human
    action: transition
    note: 使用者裁示 confirm all（P2 Task 1 requirement；citations verified）。
  - at: 2026-12-24
    by: agent
    action: create
    note: P2 roadmap Task 1（commit 53f8d98）requirement node；設計 §1a：以自身歷史 EPS×PE band
      繪河流圖判斷現在相 Relative 贵/便宜。id 以 market-data（regex 不許底線）。
  - at: 2026-12-24
    by: agent
    action: edit
    note: digest 重算（node computeDigest 為準；先前 sed 版含尾換行差異）。
  - at: 2026-12-24
    by: human
    action: transition
    note: 使用者裁示 confirm all（P2 Task 1 requirement；citations verified）。
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

