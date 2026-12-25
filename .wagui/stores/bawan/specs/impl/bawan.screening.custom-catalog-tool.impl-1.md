---
id: bawan.screening.custom-catalog-tool.impl-1
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: 開放選股實作：custom_catalog＋custom_service＋工具壳
sources:
  - path: bawan-mcp/bawan/screening/custom_catalog.py
    startLine: 1
    endLine: 258
    digest: sha256:5bf91946ec2e91b76d85e9a20f39309e159958156d32372f633fb1d3efefe7f4
    certainty: static
  - path: bawan-mcp/bawan/screening/custom_service.py
    startLine: 1
    endLine: 352
    digest: sha256:8582ed6a43b448732dae56c5b9cfb3ed338cc63443ab49d7ecaef49f00dd378f
    certainty: static
edges:
  - type: related_to
    to: bawan.screening.custom-catalog-tool
review:
  - at: 2026-12-24
    by: agent
    action: create
    note: P2 Task 5+6 impl-note：自訂欄位目錄（20 欄、6 運算子）於 custom_catalog.py；编排 service（技術
      13 欄重算、估値 3 欄快照、籌碼 4 欄 t86、universe 截斷）於 custom_service.py；工具壳
      screening_run_custom 於 tools.py。
  - at: 2026-12-24
    by: agent
    action: edit
    note: digest 重算。
  - at: 2026-12-24
    by: human
    action: transition
    note: 使用者裁示 confirm all（P2 Task 5+6 impl-note）。
---

