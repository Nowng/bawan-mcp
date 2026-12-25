---
id: bawan.macro.twei-merge.naming-constraint
type: requirement
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: twei merge — 工具命名：統一 macro_ 前綴
sources:
  - path: bawan/2026-12-17-bawan-twei-merge-plan.md
    startLine: 1
    endLine: 127
    digest: sha256:da3607512b1d9d446eadf03895f0405892151d1dd605b736530f610034ae193d
    certainty: static
edges: []
review:
  - at: 2026-12-17
    by: agent
    action: create
    note: "twei merge spec gate (plan §1): collision analysis vs 222 bawan tools — 0
      exact, 5 semantic neighbors; user ruling m14535 chose option B with twei_
      infix for generic names."
  - at: 2026-12-17
    by: sensei
    action: transition
    note: User confirmed at spec gate (m14700). Proceeding to plan Task 2.
  - at: 2026-12-17
    by: agent
    action: edit
    note: "Rename ruling m15163: all 15 macro tools unified to macro_ prefix
      (supersedes m14535 bawan_twei_/bawan_ scheme); 0 collisions verified
      against 237-tool registry. Code/tests/docs/specs all renamed."
  - at: 2026-12-19
    by: agent
    action: note
    note: Fidelity spot-check 2026-12-19（seeded stratified sample，seed
      bawan:2026-12-19）判 **drift**：節點 body 仍記載遭替換的舊命名方案（m14535 之 bawan_/twei_
      前綴）並作為現行 SHALL，與標題「統一 macro_ 前綴」及 review note 記錄之改名裁決 m15163 矛盾；且引用的 plan
      §7 數字（52/12）與 body 宣稱（exactly 29／exactly 7／53 symbols）不符。建議：body 更新為
      macro_ 方案＋修正計數引用。待人工裁決。報告：bawan/fidelity-spotcheck-2026-12-19.md。
  - at: 2026-12-19
    by: agent
    action: edit
    note: fidelity spot-check 裁決修正（用戶 ok，2026-12-19）：body 更新為 macro_ 統一前綴方案＋修正與 plan
      §1 舊方案之關係記述
---

所有 15 支 twei 合併工具 SHALL 統一冠 macro_ 前綴（sync、sync_status、search_indicators、describe_indicator、get_series、compare、latest、business_cycle、export_momentum、term_structure、credit_conditions、market_valuation、market_sentiment、global_environment、derive），SHALL NOT 使用 bawan_／twei_ 前綴或中綴——裁決 m15163 取代 m14535 之 B 方案（泛用名加 twei_ 中綴）；0 碰撞已對 237 支工具註冊表驗證。docstring SHALL 註明 macro_business_cycle（7 源儀表板：NDC 燈號＋分數＋領先/同時/落後指標，含 CBC 利率、GNP、物價、就業等跨來源脈絡與相位判讀）與 get_business_cycle_indicators（NDC 原始欄位查詢、單一來源、當月查詢）的分工，避免小模型混淆。註：plan §1 表格仍為遭取代的舊 B 方案（歷史記錄，未回改）；現行方案以本節點與 review note m15163 為準。