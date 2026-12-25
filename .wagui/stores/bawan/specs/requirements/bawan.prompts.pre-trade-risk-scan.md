---
id: bawan.prompts.pre-trade-risk-scan
type: requirement
ears: event
status: confirmed
nature: presentation
origin: explicit
confidence: 0.85
title: Pre-trade risk scan prompt template
sources:
  - path: bawan-mcp/bawan/prompts/pre_trade_risk_scan_prompt.py
    startLine: 6
    endLine: 80
    digest: sha256:bb068f191a06d38115274a99cafeac325d1020c4e69bfa6a293c8098677a2682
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

WHEN a user requests a pre-trade risk scan, THE PROMPT TEMPLATE SHALL return Chinese guidance that checks the target against TWSE and/or OTC risk lists (disposal, warning, trading-change, day-trading restrictions, margin/short-sale suspensions) and marks every list as hit or not-hit from actual tool returns.

Derives from twsemcp.prompts.pre-trade-risk-scan-prompt.pre-trade-risk-scan