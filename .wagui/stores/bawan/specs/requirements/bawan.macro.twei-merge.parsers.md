---
id: bawan.macro.twei-merge.parsers
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: twei merge — 9 官方來源 parsers 原樣移植
sources:
  - path: bawan-mcp/bawan/macro/parsers/cbc.py
    startLine: 28
    endLine: 32
    digest: sha256:7b2cd9985563485755ebfacd80430db8cc25411c235767e72ada3f9b2d2ccb00
    certainty: static
  - path: bawan-mcp/bawan/macro/parsers/securities.py
    startLine: 30
    endLine: 38
    digest: sha256:23b61318bd90676b4a68f402df79083435bb5aa411edcf71057839ba4240f9ef
    certainty: static
  - path: bawan-mcp/bawan/macro/parsers/ndc.py
    startLine: 27
    endLine: 57
    digest: sha256:4ee236b44f88f17c7e7fff1eaf1027a067e2f38a8108a12fe6a244e21d87df35
    certainty: static
  - path: bawan-mcp/bawan/macro/parsers/wide.py
    startLine: 27
    endLine: 31
    digest: sha256:1d8cbb77f84b2c981fda067d612fc1466d57eb82bd59302b9b6da64e8732b56f
    certainty: static
  - path: bawan-mcp/bawan/macro/parsers/customs.py
    startLine: 19
    endLine: 47
    digest: sha256:2d6490e466a66fd755f64fee9527ce47a19f7688984b4033639e8a9759faa67c
    certainty: static
  - path: bawan-mcp/bawan/macro/parsers/bot.py
    startLine: 20
    endLine: 29
    digest: sha256:788d86057863ab185e114930b0c4c98cbdc7a778b2d792258ccf82bf36b702a2
    certainty: static
  - path: bawan-mcp/bawan/macro/parsers/mol.py
    startLine: 18
    endLine: 25
    digest: sha256:eadbd36710eeb8ff2cc701858a94b60da4db99bd929e907237ff6e0816c6a533
    certainty: static
  - path: bawan-mcp/bawan/macro/parsers/stocks.py
    startLine: 20
    endLine: 30
    digest: sha256:9e67ca66da81dc23d8875e3fb0d1a5b1a6e7be19bab26923f1d01160e3683368
    certainty: static
  - path: bawan-mcp/bawan/macro/parsers/common.py
    startLine: 10
    endLine: 29
    digest: sha256:312952e6d3857df87fe67dab563c34a1d16308f46ee831d7d35f3a0d2760e872
    certainty: static
edges: []
review:
  - at: 2026-12-17
    by: agent
    action: create
    note: "twei merge spec gate (plan Task 2): framework-agnostic logic ported
      verbatim; zero new dependencies (httpx/pandas/mcp already in bawan
      pyproject)."
  - at: 2026-12-17
    by: sensei
    action: transition
    note: User confirmed at spec gate (m14700). Proceeding to plan Task 2.
---

WHEN 各官方來源原始載入被寫入快取 THEN 對應 parser（cbc/securities/ndc/wide/customs/bot/mol/stocks/common）SHALL 將其轉為統一指標 schema（code/name/unit/frequency/dims/value）；parsers 原樣移植至 bawan/macro/parsers/（僅改 import 前綴），移植後以 bawan venv（Python 3.13）測試為準（twei 原要求 ≥3.14，compileall 3.13 已實測通過）。