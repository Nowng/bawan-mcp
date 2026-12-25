---
id: bawan.prompts.foreign-investment-analysis
type: requirement
ears: event
status: confirmed
nature: presentation
origin: explicit
confidence: 0.85
title: Foreign investment analysis prompt template
sources:
  - path: bawan-mcp/bawan/prompts/foreign_investment_analysis_prompt.py
    startLine: 6
    endLine: 77
    digest: sha256:7140da4a5b442a494930e4561987c08e77cf74e1de6955104f1a43ec036d4779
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

WHEN a user requests foreign investment analysis, THE PROMPT TEMPLATE SHALL return Chinese guidance for industry, top-holdings, or single-stock analysis, directing the agent to call the matching TWSE foreign-holdings tools and to base every conclusion only on actual tool returns.

Derives from twsemcp.prompts.foreign-investment-analysis-prompt.foreign-investment-analysis