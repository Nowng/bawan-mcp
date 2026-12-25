---
id: bawan.macro-parsers-common.parse-error
type: requirement
ears: unwanted
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Raise ParseError on structural payload violations
sources:
  - path: bawan-mcp/bawan/macro/parsers/common.py
    startLine: 30
    endLine: 31
    digest: sha256:2ab3b77eaca2247f843eaaf4e3f2f1746d841d41a4f46550a8baf78461996e4a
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
---

IF a source payload violates the source's documented structure, THEN THE MACRO PARSER SHALL raise ParseError, a ValueError subclass carrying the violation message.