---
id: bawan.macro.parsers.mol.parse-mol
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Parse MOL monthly indicators into series
sources:
  - path: bawan-mcp/bawan/macro/parsers/mol.py
    startLine: 18
    endLine: 25
    digest: sha256:eadbd36710eeb8ff2cc701858a94b60da4db99bd929e907237ff6e0816c6a533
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

WHEN given a MOL (Ministry of the Interior) monthly-indicator payload, THE MOL PARSER SHALL decode the JSON array of wide row objects and build a monthly-frequency series keyed by the 日期（月別） date column, raising ParseError when the payload is not valid JSON or not an array.