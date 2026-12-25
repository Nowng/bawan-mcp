---
id: bawan.backtest.reporting.generate-report
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Write the HTML report and return the payload
sources:
  - path: bawan-mcp/bawan/backtest/reporting.py
    startLine: 211
    endLine: 247
    digest: sha256:31f8ef4084adc1b9696fe2bd09774a382cab37d5dd169cb33b3163dc7b04f15e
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

WHEN a backtest result with strategy and symbol labels is supplied, THE REPORT GENERATOR SHALL validate the labels, adapt the result, write the self-contained HTML report into the output directory (CWD-relative reports/ by default) under a timestamped filename, and return the path, labels, timestamp, and the concise eight-metric stats; chart data never leaves the module.