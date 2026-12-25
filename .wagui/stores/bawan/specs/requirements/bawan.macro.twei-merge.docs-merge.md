---
id: bawan.macro.twei-merge.docs-merge
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: twei merge — 文件與 skills 合併
sources:
  - path: bawan/2026-12-17-bawan-twei-merge-plan.md
    startLine: 1
    endLine: 127
    digest: sha256:da3607512b1d9d446eadf03895f0405892151d1dd605b736530f610034ae193d
    certainty: static
  - path: bawan-mcp/skills/bawan-mcp.md
    startLine: 1
    endLine: 2323
    digest: sha256:bf16c3a158cfb7ca2b319a332e8c8afaad3becaa973def362ae39e19b99ba270
    certainty: static
  - path: bawan-mcp/README.md
    startLine: 1
    endLine: 279
    digest: sha256:161548cf8d645707537f8fbdf5427f8422fdf6a8a042edc97a194cc30faa4061
    certainty: static
  - path: bawan-mcp/skills/bawan-macro-analysis.md
    startLine: 1
    endLine: 214
    digest: sha256:8bbf07a0f037330144a270584d7cb9368b99ad755aed473e5c8730b3c372a58a
    certainty: static
edges: []
review:
  - at: 2026-12-17
    by: agent
    action: create
    note: "twei merge spec gate (plan Task 6): user requirement (3) — docs and
      skills must be merged correctly; tool-interface content goes into
      bawan-mcp.md category, analysis discipline into new playbook."
  - at: 2026-12-17
    by: sensei
    action: transition
    note: User confirmed at spec gate (m14700). Proceeding to plan Task 2.
  - at: 2026-12-17
    by: agent
    action: edit
    note: "Source digests refreshed for renamed docs: bawan-mcp.md 1-1938 and
      README.md 1-260 (macro_ rename, m15163). plan.md + twei/skills sources
      unchanged (frozen)."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for legitimate post-merge edits: bawan-mcp.md
      1-1938→1-2107 (macro_ rename 772bd55 + Phase 1b TA-Lib/價格歷史 983264c),
      README.md 1-260→1-270 (same). Merge evidence content unchanged; plan.md +
      twei/skills sources frozen/verified."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for legitimate §3A docs edits: bawan-mcp.md
      1-2107→1-2169 (factor 工具包 3 支、246 計數、索引 15 列、## 15 節), README.md
      1-270→1-271 (246 計數＋factor 分類列). Merge evidence content unchanged; plan.md
      + twei/skills sources frozen/verified."
  - at: 2026-12-17
    by: agent
    action: create
    note: "twei merge spec gate (plan Task 6): user requirement (3) — docs and
      skills must be merged correctly; tool-interface content goes into
      bawan-mcp.md category, analysis discipline into new playbook."
  - at: 2026-12-17
    by: sensei
    action: transition
    note: User confirmed at spec gate (m14700). Proceeding to plan Task 2.
  - at: 2026-12-17
    by: agent
    action: edit
    note: "Source digests refreshed for renamed docs: bawan-mcp.md 1-1938 and
      README.md 1-260 (macro_ rename, m15163). plan.md + twei/skills sources
      unchanged (frozen)."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for legitimate post-merge edits: bawan-mcp.md
      1-1938→1-2107 (macro_ rename 772bd55 + Phase 1b TA-Lib/價格歷史 983264c),
      README.md 1-260→1-270 (same). Merge evidence content unchanged; plan.md +
      twei/skills sources frozen/verified."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for legitimate §3A docs edits: bawan-mcp.md
      1-2107→1-2169 (factor 工具包 3 支、246 計數、索引 15 列、## 15 節), README.md
      1-270→1-271 (246 計數＋factor 分類列). Merge evidence content unchanged; plan.md
      + twei/skills sources frozen/verified."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for legitimate §3D docs edits: bawan-mcp.md
      1-2169→1-2210 (scheduler 4 支、250 計數、索引列 16、## 16 節), README.md 1-271→1-272
      (250 計數＋scheduler 分類列). Merge evidence content unchanged; plan.md +
      twei/skills sources frozen/verified."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for §3D docs edits (scheduler 250 工具): bawan-mcp.md
      1-2169→1-2210、README.md 1-271→1-272。"
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for §3C docs edits (options 3 支、253 計數): bawan-mcp.md
      1-2210→1-2246（options_implied_volatility/options_greeks/options_iv_surface
      條目＋索引＋## 16 節 options 子段）、README.md 1-272（計數 250→253＋options 分類列）。Merge
      evidence content unchanged; plan.md + twei/skills sources
      frozen/verified."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for live-wrapper docs edit (options_iv_surface_live 21
      支 derivatives、254 計數): skills/bawan-mcp.md 1-2246→1-2256、README.md
      1-272（計數 253→254＋derivatives 20→21＋live 條目）。Merge evidence content
      unchanged; plan.md + twei/skills sources frozen/verified."
  - at: 2026-12-19
    by: agent
    action: edit
    note: "Digests refreshed for §3C weekly-contract docs edit: bawan-mcp.md
      1-2256（options_iv_surface_live 條目 contract token 格式＋provenance 多系列說明）;
      README.md unchanged (1-272 still ok). Merge evidence content unchanged;
      plan.md + twei/skills sources frozen/verified."
  - at: 2026-12-23
    by: sensei
    action: edit
    note: "needs-edit re-citation (owner decision A, 2026-12-23): dead sources
      twei/skills/twei.md:1-359 and twei/skills/taiwan-macro-analysis.md:1-206
      re-cited to the live adapted playbook
      bawan-mcp/skills/bawan-macro-analysis.md:1-214. (twei tree deleted
      2026-12-23; body kept as historical merge record.)"
  - at: 2026-12-17
    by: agent
    action: create
    note: "twei merge spec gate (plan Task 6): user requirement (3) — docs and
      skills must be merged correctly; tool-interface content goes into
      bawan-mcp.md category, analysis discipline into new playbook."
  - at: 2026-12-17
    by: sensei
    action: transition
    note: User confirmed at spec gate (m14700). Proceeding to plan Task 2.
  - at: 2026-12-17
    by: agent
    action: edit
    note: "Source digests refreshed for renamed docs: bawan-mcp.md 1-1938 and
      README.md 1-260 (macro_ rename, m15163). plan.md + twei/skills sources
      unchanged (frozen)."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for legitimate post-merge edits: bawan-mcp.md
      1-1938→1-2107 (macro_ rename 772bd55 + Phase 1b TA-Lib/價格歷史 983264c),
      README.md 1-260→1-270 (same). Merge evidence content unchanged; plan.md +
      twei/skills sources frozen/verified."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for legitimate §3A docs edits: bawan-mcp.md
      1-2107→1-2169 (factor 工具包 3 支、246 計數、索引 15 列、## 15 節), README.md
      1-270→1-271 (246 計數＋factor 分類列). Merge evidence content unchanged; plan.md
      + twei/skills sources frozen/verified."
  - at: 2026-12-17
    by: agent
    action: create
    note: "twei merge spec gate (plan Task 6): user requirement (3) — docs and
      skills must be merged correctly; tool-interface content goes into
      bawan-mcp.md category, analysis discipline into new playbook."
  - at: 2026-12-17
    by: sensei
    action: transition
    note: User confirmed at spec gate (m14700). Proceeding to plan Task 2.
  - at: 2026-12-17
    by: agent
    action: edit
    note: "Source digests refreshed for renamed docs: bawan-mcp.md 1-1938 and
      README.md 1-260 (macro_ rename, m15163). plan.md + twei/skills sources
      unchanged (frozen)."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for legitimate post-merge edits: bawan-mcp.md
      1-1938→1-2107 (macro_ rename 772bd55 + Phase 1b TA-Lib/價格歷史 983264c),
      README.md 1-260→1-270 (same). Merge evidence content unchanged; plan.md +
      twei/skills sources frozen/verified."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for legitimate §3A docs edits: bawan-mcp.md
      1-2107→1-2169 (factor 工具包 3 支、246 計數、索引 15 列、## 15 節), README.md
      1-270→1-271 (246 計數＋factor 分類列). Merge evidence content unchanged; plan.md
      + twei/skills sources frozen/verified."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for legitimate §3D docs edits: bawan-mcp.md
      1-2169→1-2210 (scheduler 4 支、250 計數、索引列 16、## 16 節), README.md 1-271→1-272
      (250 計數＋scheduler 分類列). Merge evidence content unchanged; plan.md +
      twei/skills sources frozen/verified."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for §3D docs edits (scheduler 250 工具): bawan-mcp.md
      1-2169→1-2210、README.md 1-271→1-272。"
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for §3C docs edits (options 3 支、253 計數): bawan-mcp.md
      1-2210→1-2246（options_implied_volatility/options_greeks/options_iv_surface
      條目＋索引＋## 16 節 options 子段）、README.md 1-272（計數 250→253＋options 分類列）。Merge
      evidence content unchanged; plan.md + twei/skills sources
      frozen/verified."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Digests refreshed for live-wrapper docs edit (options_iv_surface_live 21
      支 derivatives、254 計數): skills/bawan-mcp.md 1-2246→1-2256、README.md
      1-272（計數 253→254＋derivatives 20→21＋live 條目）。Merge evidence content
      unchanged; plan.md + twei/skills sources frozen/verified."
  - at: 2026-12-19
    by: agent
    action: edit
    note: "Digests refreshed for §3C weekly-contract docs edit: bawan-mcp.md
      1-2256（options_iv_surface_live 條目 contract token 格式＋provenance 多系列說明）;
      README.md unchanged (1-272 still ok). Merge evidence content unchanged;
      plan.md + twei/skills sources frozen/verified."
  - at: 2026-12-23
    by: sensei
    action: edit
    note: "needs-edit re-citation (owner decision A, 2026-12-23): dead sources
      twei/skills/twei.md:1-359 and twei/skills/taiwan-macro-analysis.md:1-206
      re-cited to the live adapted playbook
      bawan-mcp/skills/bawan-macro-analysis.md:1-214. (twei tree deleted
      2026-12-23; body kept as historical merge record.)"
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

合併後文件 SHALL 更新：README.md（資料來源＋7 官方統計源、安裝章節加 macro sync、工具計數 222→237、版權章節加 twei attribution「MIT © 2026 Nowng，凍存於 stock/twei」）；skills/bawan-mcp.md 新增「總經／金融統計（macro）」分類 15 支工具＋參數＋範例並更新索引計數；新 skills/bawan-macro-analysis.md（改編自 twei/skills/taiwan-macro-analysis.md，工具名換新命名，與 bawan-market-overview.md cross-ref 分工：macro＝總經位置、market-overview＝大盤技術/籌碼）；skills/bawan-market-overview.md Step 7 總經事件段引用 macro 工具。twei/skills/*.md 隨 repo 凍存、不搬入 bawan-mcp。