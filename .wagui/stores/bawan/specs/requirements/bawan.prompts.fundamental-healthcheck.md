---
id: bawan.prompts.fundamental-healthcheck
type: requirement
ears: event
status: confirmed
nature: presentation
origin: explicit
confidence: 0.85
title: Fundamental health check prompt template
sources:
  - path: bawan-mcp/bawan/prompts/company_fundamental_healthcheck_prompt.py
    startLine: 6
    endLine: 103
    digest: sha256:911399e0db4b84bc69a5df3fc4181e0655d7a6d7fc3bb979fd15e0516949bcb8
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

WHEN a user requests a fundamental financial-statement health check on a stock, THE PROMPT TEMPLATE SHALL return Chinese guidance covering profitability, growth, financial structure, dividend policy, and corporate governance, escalating the tool set with depth quick/standard/deep, and requiring every number to come from actual tool returns.

Derives from twsemcp.prompts.company-fundamental-healthcheck-prompt.company-fundamental-healthcheck