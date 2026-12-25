---
id: bawan.marketdata.mops-client
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: MOPS Client
sources:
  - path: bawan-mcp/bawan/sources/mops/client.py
    startLine: 71
    endLine: 79
    digest: sha256:f660de62f0736a18e88dfe98ae4fb406180578df077cc4c8783c0fe7fcbf8a21
    certainty: static
  - path: bawan-mcp/bawan/sources/mops/client.py
    startLine: 53
    endLine: 68
    digest: sha256:86753ced1b852e0dfa00dd8494ff2fad06cb76de24fba87fd1acd1a2093ea1c7
    certainty: static
  - path: bawan-mcp/bawan/sources/mops/client.py
    startLine: 188
    endLine: 192
    digest: sha256:7b0a82b49b7fd7de8cb2db0ed5f313478128785f7d152a200116a4024bc48d9c
    certainty: static
  - path: bawan-mcp/bawan/sources/mops/client.py
    startLine: 195
    endLine: 199
    digest: sha256:914df71acb83f71d29e525ebef0e76f833e2c723758e3ad0780c5ab4abe19b07
    certainty: static
edges: []
review:
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN a legacy ajax page is queried, THE MOPS CLIENT SHALL POST the form to the mopsov site with MOPS_LEGACY_HIDDEN_FIELDS merged in — without them the old site answers with an empty shell page — and return the body decoded as UTF-8; WHEN a MOPS API query is posted, THE MOPS CLIENT SHALL return the result payload on code 200, None on code 406 (no matching data), and RAISE MopsQueryError on any other non-200 code so the tool reports the upstream message; a non-dict response raises ValueError; WHEN a MOPS HTML page is parsed for a table id, THE MOPS PARSER SHALL return that table's rows — header rows included — as lists of whitespace-normalized text cells; WHEN a legacy MOPS page without table ids is parsed, THE MOPS PARSER SHALL return every top-level table as its own list of text-cell rows.

Derives from twsemcp.utils.mops.mops-legacy-post, twsemcp.utils.mops.mops-post, twsemcp.utils.mops.parse-html-table, twsemcp.utils.mops.parse-html-tables