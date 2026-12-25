---
id: bawan.macro.parsers.wide.series-from-records
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Convert wide records to one Series per column
sources:
  - path: bawan-mcp/bawan/macro/parsers/wide.py
    startLine: 32
    endLine: 78
    digest: sha256:da6d82a952ae064530921f38a002d4b4985b7abf3e81981a2d5f1cc44891689d
    certainty: static
edges: []
review:
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN given a list of wide row objects, THE WIDE PARSER SHALL emit one Series per non-date, non-skipped column, parsing each date via the normalizer (raising ParseError on a missing date) and keeping missing cells as raw None; with lenient=False an unparseable cell raises ParseError, while lenient=True keeps the raw text with a None value. Empty records or no value columns raise ParseError.