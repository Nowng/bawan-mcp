---
id: bawan.screening.custom-catalog-tool
type: requirement
ears: state
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: 開放條件選股工具（screening_run_custom＋custom_catalog）
sources:
  - path: bawan-mcp/docs/superpowers/plans/2026-12-24-p2-roadmap.md
    startLine: 326
    endLine: 359
    digest: sha256:32d56219c23ab0b7032f49828d3bb2ea6a6a1afbd6c6c91d1da9d8cf7035a93e
    certainty: static
  - path: bawan-mcp/docs/superpowers/plans/2026-12-24-p2-roadmap.md
    startLine: 360
    endLine: 397
    digest: sha256:ba0c50a7708d2af53c64525ec766a53cd6f00d61f539787a4fdf862697e1b407
    certainty: static
  - path: bawan-mcp/docs/design/2026-12-24-p2-roadmap-design.md
    startLine: 102
    endLine: 122
    digest: sha256:300ef9ddfe61857a85e68805ef0d38ef9ed4d76490ad435526330741f73c29e5
    certainty: static
edges: []
review:
  - at: 2026-12-24
    by: agent
    action: create
    note: P2 roadmap Task 5+6（commits 495a01e＋3d07f7c）requirement node；設計
      §開放條件選股。獨立性紅線：不改 screens.py、不合併 value_tools（§E 裁示）。
  - at: 2026-12-24
    by: agent
    action: edit
    note: digest 重算。
  - at: 2026-12-24
    by: human
    action: transition
    note: 使用者裁示 confirm all（P2 Task 5+6 requirement）。
  - at: 2026-12-24
    by: agent
    action: create
    note: P2 roadmap Task 5+6（commits 495a01e＋3d07f7c）requirement node；設計
      §開放條件選股。獨立性紅線：不改 screens.py、不合併 value_tools（§E 裁示）。
  - at: 2026-12-24
    by: agent
    action: edit
    note: digest 重算。
  - at: 2026-12-24
    by: human
    action: transition
    note: 使用者裁示 confirm all（P2 Task 5+6 requirement）。
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

