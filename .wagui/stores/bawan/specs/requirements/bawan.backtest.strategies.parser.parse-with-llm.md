---
id: bawan.backtest.strategies.parser.parse-with-llm
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Parse strategy with configured LLM and degrade
sources:
  - path: bawan-mcp/bawan/backtest/strategies/parser.py
    startLine: 274
    endLine: 359
    digest: sha256:4501be7079697c00df842525b7455a5b5b8a87da126d37dee4c87fca71fea45b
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

WHEN a caller requests an LLM-backed parse of a strategy description, THE STRATEGY PARSER SHALL invoke the configured BYOK LLM with a prompt listing the available strategy templates and return the parsed JSON object marked method 'llm' on success. IF no LLM is configured, its provider package is missing, or the response is not a JSON object, THEN THE STRATEGY PARSER SHALL degrade to parse_simple and mark the result method 'simple_degraded'.