---
id: bawan.macro.parsers.stocks.parse-stocks
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Parse listed and OTC stock valuation snapshots
sources:
  - path: bawan-mcp/bawan/macro/parsers/stocks.py
    startLine: 20
    endLine: 30
    digest: sha256:9e67ca66da81dc23d8875e3fb0d1a5b1a6e7be19bab26923f1d01160e3683368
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

WHEN a stocks JSON payload and source tag are supplied, THE STOCKS PARSER SHALL decode the JSON and convert the wide valuation records into monthly series keyed by 年月, skipping the 公告日期 publication key and prefixing codes with the tag. IF the payload fails to decode or is not a JSON array, THEN THE STOCKS PARSER SHALL raise ParseError.