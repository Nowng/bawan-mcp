---
id: bawan.market-data.river-chart-tool.impl-1
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: 河流圖實作：valuation_river＋valuation_history service
sources:
  - path: bawan-mcp/bawan/market_data/market/valuation_river.py
    startLine: 1
    endLine: 117
    digest: sha256:235170488f4abeb6c310f0a1bedc26a72c3d0f6a0dbbc144e21b5f71b9343050
    certainty: static
  - path: bawan-mcp/bawan/market_data/services/valuation_history.py
    startLine: 1
    endLine: 98
    digest: sha256:5e3b3e424ca2895433227ee55466f06ffca22faec851ecc2eb686e5b425c8173
    certainty: static
edges:
  - type: related_to
    to: bawan.market-data.river-chart-tool
review:
  - at: 2026-12-24
    by: agent
    action: create
    note: P2 Task 1 impl-note。Spike 結論：BWIBBU_d 逐日歷史深度足以繪帶（5/25/50/75/95 百分位、每 5
      交易日抽樣 1 點）；上櫃 thị trường 依 spike 結果標註。
  - at: 2026-12-24
    by: agent
    action: note
    note: 筆誤更正：前一 note 中「上櫃 thị trường」應為「上櫃市場」；Spike 結論＝BWIBBU_d 逐日歷史深度足以繪帶，上櫃部分依
      spike 結果標註。
  - at: 2026-12-24
    by: agent
    action: edit
    note: digest 重算。Spike 結論更正：BWIBBU_d 逐日歷史深度足以繪帶；上櫃个股若無估值資料→data_notes
      標註（valuation_river.py:95）。
  - at: 2026-12-24
    by: human
    action: transition
    note: 使用者裁示 confirm all（P2 Task 1 impl-note）。
---

