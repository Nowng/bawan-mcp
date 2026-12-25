---
id: bawan.marketdata.mops-financial-statements-tools
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: MOPS Financial Statements Tools
sources:
  - path: bawan-mcp/bawan/market_data/mops/financial_statements.py
    startLine: 83
    endLine: 95
    digest: sha256:59751466aebc6dc825da449b12bd5349545dbf8de24c3860f6dc8e8577b0ab13
    certainty: static
  - path: bawan-mcp/bawan/market_data/mops/financial_statements.py
    startLine: 99
    endLine: 111
    digest: sha256:cdad9edc24d0eaa236d210173dfaede8e7da9137a3c8543dca040cd8f0562a49
    certainty: static
  - path: bawan-mcp/bawan/market_data/mops/financial_statements.py
    startLine: 66
    endLine: 79
    digest: sha256:335355993af38ff65ef50852c12248db6dd174a03720f9ea1b5f560ea8940707
    certainty: static
  - path: bawan-mcp/bawan/market_data/mops/financial_statements.py
    startLine: 48
    endLine: 62
    digest: sha256:a016f992d5eceda0f871f64d363b7a1e27df039a703be7c88e447b3a9ad18f0b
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
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN a caller queries a company's balance sheet with an optional AD/ROC year and season (1–4, default latest quarter), THE BAWAN SERVER SHALL return the MOPS balance sheet in the company's industry format with comparison dates, or a not-found message when unavailable; WHEN a caller queries a company's cash-flow statement with an optional AD/ROC year and season (1–4, default latest quarter), THE BAWAN SERVER SHALL return the MOPS year-to-date cash-flow statement in the company's industry format with prior-year comparison, or a not-found message when unavailable; WHEN a caller queries a company's consolidated income statement with an optional AD/ROC year and season (1–4, default latest quarter), THE BAWAN SERVER SHALL return the MOPS income statement in the company's industry format with comparison columns, or a not-found message when unavailable; WHEN a statement query is issued for a company code, THE BAWAN SERVER SHALL fetch the latest quarter when both year and season are empty, validate that year and season (1–4) are given together otherwise, and return the rendered statement or a not-found message.

Derives from twsemcp.tools.mops.financial-statements.get-company-balance-sheet, twsemcp.tools.mops.financial-statements.get-company-cash-flow-statement, twsemcp.tools.mops.financial-statements.get-company-income-statement, twsemcp.tools.mops.financial-statements.query