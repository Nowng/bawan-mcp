---
id: bawan.prompts.taifex-derivatives
type: requirement
ears: event
status: confirmed
nature: presentation
origin: explicit
confidence: 0.85
title: TAIFEX derivatives analysis prompt template
sources:
  - path: bawan-mcp/bawan/prompts/taifex_derivatives_prompt.py
    startLine: 6
    endLine: 83
    digest: sha256:5fa469d23338daf58e6c11ab6875f1eea5087f23679a7f547fba2d2a3514f604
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

WHEN a user requests TAIFEX futures/options analysis, THE PROMPT TEMPLATE SHALL return Chinese guidance for scope sentiment, positioning, options_structure, or comprehensive, directing the agent to analyze derivatives positioning from TAIFEX OpenAPI data only.

Derives from twsemcp.prompts.taifex-derivatives-prompt.taifex-derivatives