---
id: bawan.derivatives.options.pricer.normalize-option-type
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Normalize the option type string
sources:
  - path: bawan-mcp/bawan/derivatives/options/pricer.py
    startLine: 80
    endLine: 86
    digest: sha256:60e72c6308140edd8c9115035a5eaf6e042b4dc585f49c56490ef0899db98df4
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

WHEN an option type is given, THE OPTIONS PRICER SHALL normalize it case-insensitively to 'call' or 'put', accepting the single-letter aliases 'c' and 'p', or raise ValueError for anything else.