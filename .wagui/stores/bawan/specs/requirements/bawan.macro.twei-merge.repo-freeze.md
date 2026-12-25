---
id: bawan.macro.twei-merge.repo-freeze
type: requirement
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: twei merge — twei repo 凍存歸檔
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
    note: "twei merge spec gate (plan Task 7): freeze executed after merge lands;
      twei history preserved in place at stock/twei."
  - at: 2026-12-17
    by: sensei
    action: transition
    note: User confirmed at spec gate (m14700). Proceeding to plan Task 2.
---

twei repo SHALL 凍存歸檔（用戶決定③）：git tag archive/frozen-031701e＋README 頂部歸檔註記（唯讀）；其 specs/、facts/、runs/ 保留作為歷史記錄（stock store 只新建 bawan.macro.twei-merge.* 節點描述合併後行為，不搬 twei specs originals）；程式碼以 copy＋attribution 進入 bawan-mcp；spike/ 不搬移。