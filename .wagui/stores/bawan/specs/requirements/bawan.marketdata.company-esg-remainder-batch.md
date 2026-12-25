---
id: bawan.marketdata.company-esg-remainder-batch
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Company ESG Remainder — 19 SIMPLE_ESG_TOOLS
sources:
  - path: bawan-mcp/bawan/market_data/company/esg.py
    startLine: 61
    endLine: 155
    digest: sha256:4edb543283226ef4672d27eaebdef237a737478d6523c77521862af0c642939c
    certainty: static
edges: []
review:
  - at: 2026-12-16
    by: agent
    action: create
    note: "KF-D spec-first: 19 SIMPLE_ESG_TOOLS entries deferred by P2a conflict-#1,
      user ruling Q1 (port all 19 incl. L_20/L_17/L_15). Plan
      bawan/2026-12-16-bawan-ksection-remainder-plan.md Task 1."
  - at: 2026-12-16
    by: agent
    action: transition
    note: "KF-D Task 1: citations 3/3 verified passRate 1.0; awaiting human confirm
      (contract §3 gate, plan Task 1 Step 2)."
  - at: 2026-12-16
    by: sensei
    action: transition
    note: "KF-D human confirm gate: user approved 3 KF-D spec nodes (ESG-19,
      financials-1, broker-9) per Q1–Q3 rulings; verify_citations 3/3 passRate
      1.0."
  - at: 2026-12-16
    by: agent
    action: note
    note: "KF-D closed 2026-12-16: 19 tools ported verbatim →
      bawan/market_data/company/esg.py EXTRA_COMPANY_TOOLS (commit 317cac8;
      behaviour tests 88af4e3); live smoke 19/19 green (1aa8867); probe 211
      tools zero-warning; default suite 2889 passed. Report
      bawan-mcp/bawan/followup-ksection-report-D.md."
  - at: 2026-12-16
    by: agent
    action: create
    note: "KF-D spec-first: 19 SIMPLE_ESG_TOOLS entries deferred by P2a conflict-#1,
      user ruling Q1 (port all 19 incl. L_20/L_17/L_15). Plan
      bawan/2026-12-16-bawan-ksection-remainder-plan.md Task 1."
  - at: 2026-12-16
    by: agent
    action: transition
    note: "KF-D Task 1: citations 3/3 verified passRate 1.0; awaiting human confirm
      (contract §3 gate, plan Task 1 Step 2)."
  - at: 2026-12-16
    by: sensei
    action: transition
    note: "KF-D human confirm gate: user approved 3 KF-D spec nodes (ESG-19,
      financials-1, broker-9) per Q1–Q3 rulings; verify_citations 3/3 passRate
      1.0."
  - at: 2026-12-16
    by: agent
    action: note
    note: "KF-D closed 2026-12-16: 19 tools ported verbatim →
      bawan/market_data/company/esg.py EXTRA_COMPANY_TOOLS (commit 317cac8;
      behaviour tests 88af4e3); live smoke 19/19 green (1aa8867); probe 211
      tools zero-warning; default suite 2889 passed. Report
      bawan-mcp/bawan/followup-ksection-report-D.md."
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

