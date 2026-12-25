---
id: bawan.macro.twei-merge.cbc-cert-constraint
type: requirement
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: twei merge — CBC API 憑證鏈例外（verify=False 限 cpx.cbc.gov.tw）
sources:
  - path: bawan-mcp/bawan/macro/sync.py
    startLine: 91
    endLine: 96
    digest: sha256:7c2fae642921993e9c7a84569188880a0a8f394d92ea1d9b002e0bec4e2511ca
    certainty: static
  - path: bawan-mcp/bawan/macro/sync.py
    startLine: 188
    endLine: 191
    digest: sha256:60b6e51b4b69d238d15803a46701e5e6cea66f10ae75dae2023423efaa223abe
    certainty: static
edges: []
review:
  - at: 2026-12-17
    by: agent
    action: create
    note: "twei merge spec gate (plan §4 risk 5): carries over twei frozen
      constraint; security note preserved in code comment after port."
  - at: 2026-12-17
    by: sensei
    action: transition
    note: User confirmed at spec gate (m14700). Proceeding to plan Task 2.
  - at: 2026-12-23
    by: sensei
    action: edit
    note: "needs-edit re-citation (owner decision A, 2026-12-23): frozen twei/ tree
      deleted from stock/; dead source
      twei/specs/requirements/constraint.cbc.cert-chain.md:1-34 re-cited to its
      live carrier bawan-mcp/bawan/macro/sync.py:188-191 (constraint comment +
      scoped verify=False call). Body kept as historical merge record."
---

WHEN 同步 CBC 央行 API（cpx.cbc.gov.tw）THEN 系統 SHALL 使用 verify=False（該站憑證鏈問題，twei constraint.cbc.cert-chain）；此例外 SHALL 僅限 CBC 來源呼叫並保留原始 attribution 註解，SHALL NOT 擴散到其它 6 個來源。移植時保留 sync.py 的 fetch(verify=...) 參數化設計。