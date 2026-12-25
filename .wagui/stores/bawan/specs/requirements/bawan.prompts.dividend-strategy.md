---
id: bawan.prompts.dividend-strategy
type: requirement
ears: event
status: confirmed
nature: presentation
origin: explicit
confidence: 0.85
title: Dividend investment strategy prompt template
sources:
  - path: bawan-mcp/bawan/prompts/dividend_investment_strategy_prompt.py
    startLine: 6
    endLine: 128
    digest: sha256:c445228516dd27aeca830b09b112a43a33ab2d345128254639b4e97e4f4edd20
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

WHEN a user requests a dividend investment strategy, THE PROMPT TEMPLATE SHALL return Chinese guidance for strategy types high_yield, growth, timing, and sector across a quarterly or annual horizon, mapping each to a prescribed TWSE tool flow and forbidding template numbers from being treated as real data.

Derives from twsemcp.prompts.dividend-investment-strategy-prompt.dividend-investment-strategy