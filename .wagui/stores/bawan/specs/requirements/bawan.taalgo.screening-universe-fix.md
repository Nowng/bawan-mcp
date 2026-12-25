---
id: bawan.taalgo.screening-universe-fix
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.95
title: TA/algo — Phase 1b：篩選 universe 修復（幽靈工具＋md_stocks 寫入器）
sources:
  - path: bawan/2026-12-18-bawan-ta-algo-roadmap-plan.md
    startLine: 1
    endLine: 106
    digest: sha256:f3926a051424ed43a71f3a17cb0ee2e3bafce28956d9784a72a6903c6926611e
    certainty: static
  - path: bawan-mcp/bawan/market_data/history/price_history.py
    startLine: 1
    endLine: 131
    digest: sha256:7140232145927ba6122b48c6f4aae60b414cd36dbd5a20b6faee45f890e13eed
    certainty: static
  - path: bawan-mcp/bawan/market_data/services/price_history.py
    startLine: 1
    endLine: 227
    digest: sha256:ad067c5fb5075d8f9697adca2c684e508e97d3bae7551663aa3a4e5d372ceeb9
    certainty: static
  - path: bawan-mcp/bawan/screening/data.py
    startLine: 1
    endLine: 261
    digest: sha256:43f15da86b76a981ee81d5cfc724e36e0636b5fd842c119446e097043164dca7
    certainty: static
  - path: bawan-mcp/bawan/market_data/universe.py
    startLine: 1
    endLine: 38
    digest: sha256:f439d380c35607205dca7f56d990f92ba9ea39ca4c2cc6eabc6965cd946af264
    certainty: static
  - path: bawan-mcp/bawan/screening/tools.py
    startLine: 22
    endLine: 32
    digest: sha256:15d6469090f32331202db2d48c34c0b5386874a0a0f145027d4fa2a3d5c709d2
    certainty: static
  - path: bawan-mcp/bawan/portfolio/market_adapter.py
    startLine: 47
    endLine: 110
    digest: sha256:27f571041590f186460d012d551cd3da58bf1db0a3942f1634932bb2c2253bed
    certainty: static
edges: []
review:
  - at: 2026-12-18
    by: agent
    action: create
    note: Roadmap Phase 1b；逆向來源本地 maverick-mcp。
  - at: 2026-12-18
    by: agent
    action: transition
    note: 六裁決已拍板（m15401），送審。
  - at: 2026-12-18
    by: user
    action: transition
    note: 使用者裁示確認（m15494）。
  - at: 2026-12-18
    by: agent
    action: create
    note: Roadmap Phase 1b；逆向來源本地 maverick-mcp。
  - at: 2026-12-18
    by: agent
    action: transition
    note: 六裁決已拍板（m15401），送審。
  - at: 2026-12-18
    by: user
    action: transition
    note: 使用者裁示確認（m15494）。
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

