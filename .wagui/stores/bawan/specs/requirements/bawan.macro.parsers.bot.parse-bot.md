---
id: bawan.macro.parsers.bot.parse-bot
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Parse BoT annual indicator records
sources:
  - path: bawan-mcp/bawan/macro/parsers/bot.py
    startLine: 20
    endLine: 29
    digest: sha256:788d86057863ab185e114930b0c4c98cbdc7a778b2d792258ccf82bf36b702a2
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

WHEN the BoT payload is parsed, THE BoT PARSER SHALL decode the JSON array of annual records keyed by 年月 and produce series with a tag-scoped code prefix, keeping rate-range targets as raw text with midpoint values in lenient mode. IF the payload fails JSON decoding or is not a JSON array, THEN it raises ParseError.