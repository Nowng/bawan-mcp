---
id: bawan.prompts.institutional-flow
type: requirement
ears: event
status: confirmed
nature: presentation
origin: explicit
confidence: 0.85
title: Institutional investor flow prompt template
sources:
  - path: bawan-mcp/bawan/prompts/institutional_flow_prompt.py
    startLine: 6
    endLine: 86
    digest: sha256:2ff454fbb0cbf78769a4ae8ac32e8cd38f07daf6cb702741f8a6eaa1007922c9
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

WHEN a user requests three-major-institutional-investor flow analysis, THE PROMPT TEMPLATE SHALL return Chinese guidance for targets market, stock, foreign_focus, and otc, directing the agent to fetch institutional buy/sell data, cross-check futures positioning, and use only real tool data.

Derives from twsemcp.prompts.institutional-flow-prompt.institutional-flow