---
id: bawan.macro.parsers.ndc.parse-ndc
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.8
title: Parse the NDC business-cycle zip payload
sources:
  - path: bawan-mcp/bawan/macro/parsers/ndc.py
    startLine: 58
    endLine: 84
    digest: sha256:a8f2bc349232d91c1a4bef2a4e1872721d94cddb6e58846e9cb315e6dbf810e9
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

WHEN given the NDC zip payload, THE NDC PARSER SHALL skip manifest and schema files, decode each data CSV trying UTF-8-sig, UTF-8, Big5, and CP950 in order, and return the parsed series; it raises ParseError for an unreadable zip, missing data CSVs, or undecodable files.