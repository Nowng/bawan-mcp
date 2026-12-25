---
id: bawan.analyst.impl-consensus
type: impl-note
ears: ubiquitous
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: get_analyst_consensus 工具實作（yahoo_analyst client＋MCP tools）
sources:
  - path: bawan-mcp/bawan/sources/yahoo_analyst/client.py
    startLine: 56
    endLine: 92
    digest: sha256:19c672c12d0493c025f1daa1dc63d7daa986521f511bbed089f4f42a61b6d60b
    certainty: static
  - path: bawan-mcp/bawan/sources/yahoo_analyst/client.py
    startLine: 116
    endLine: 125
    digest: sha256:e06a97304924ad11ab0a5fbff8059b0410da99aa9d8cee696fed04127973b8c5
    certainty: static
  - path: bawan-mcp/bawan/sources/yahoo_analyst/client.py
    startLine: 128
    endLine: 183
    digest: sha256:70c9f32a2c0a8b0429308a26073eca0016c4c9479ea919e0aae63606b457110d
    certainty: static
  - path: bawan-mcp/bawan/sources/yahoo_analyst/client.py
    startLine: 195
    endLine: 289
    digest: sha256:14edf879beead62d771120f2e5be92bbefe980c3322606f81e0d4e8dd7a22476
    certainty: static
  - path: bawan-mcp/bawan/analyst/tools.py
    startLine: 45
    endLine: 93
    digest: sha256:1d54d88f1ef52492224112027b1cc55aa5a2665ede6476650c788a48bcd5be67
    certainty: static
  - path: bawan-mcp/bawan/analyst/tools.py
    startLine: 96
    endLine: 106
    digest: sha256:1bf4af1b98cc9c00e43b590dabd48490c4b799c9005616ed187c6f3facd18fd3
    certainty: static
  - path: bawan-mcp/bawan/analyst/tools.py
    startLine: 109
    endLine: 121
    digest: sha256:e312fac4c3d724b4f26673787eb5193468069a216b74cb6d1e0098bcce1f947c
    certainty: static
  - path: bawan-mcp/bawan/analyst/__init__.py
    startLine: 21
    endLine: 25
    digest: sha256:eda6b848e66da42d88c0314ba645a97c5f3d39275d7daee280bebad68089be91
    certainty: static
edges:
  - type: satisfies
    to: bawan.analyst.consensus
review:
  - at: 2026-12-24
    by: agent
    action: create
    note: Task 1-2 實作落地（commits 19c1e65、9205f93）：resolve_symbol（.TW 優先 fallback
      .TWO、嚴禁去字母、_resolved 快取）、YahooAnalystClient（cookie+crumb handshake
      行程內重用、quoteSummary cache_ttl=86400、非 JSON 重 handshake 一次後抛
      UpstreamFormatError、404 靠 body error.code）、parse_consensus（Decimal 全程、缺欄位
      None）、format_consensus/get_consensus_text/register_tools（@registrar.tool＋@handle_api_errors、READ_ONLY、yahoo
      tag）。測試：tests/analyst/test_client.py 8
      綠＋test_tools.py＋test_live.py（integration opt-in）。
  - at: 2026-12-24
    by: agent
    action: edit
    note: 補引用 dataclass 区块（client.py
      56-92：EpsEstimate/RatingDistribution/AnalystConsensus＝輸出契約）——覆蓋率報表 gap 修正
  - at: 2026-12-24
    by: sensei
    action: transition
    note: 用戶指示逐項 confirm（chat 2026-12-24）；pre-screen §4：8 段引用 digest 驗證通過、satisfies
      consensus、tests/analyst 全綠。
---

