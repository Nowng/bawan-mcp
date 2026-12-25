---
id: bawan.prompts.investment-screening
type: requirement
ears: event
status: confirmed
nature: presentation
origin: explicit
confidence: 0.85
title: Investment screening prompt template
sources:
  - path: bawan-mcp/bawan/prompts/investment_screening_prompt.py
    startLine: 6
    endLine: 165
    digest: sha256:679976901ee27ee555cbd47828bdd40aaf391b5e7a4f95cf7c7d5210c9ce3391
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
---

WHEN a user requests investment screening, THE PROMPT TEMPLATE SHALL return Chinese guidance screening candidates by criteria (value, growth, dividend, momentum, comprehensive) and risk level (conservative, moderate, aggressive), and requires every recommendation to be based on actual tool returns.

Derives from twsemcp.prompts.investment-screening-prompt.investment-screening