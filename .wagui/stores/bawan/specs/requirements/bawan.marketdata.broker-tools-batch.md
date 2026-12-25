---
id: bawan.marketdata.broker-tools-batch
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Broker Tools — 9 ListToolSpecs
sources:
  - path: bawan-mcp/bawan/market_data/market/broker.py
    startLine: 79
    endLine: 83
    digest: sha256:e9378fa37e5552c2ef046738bea8a0140fbe8b00acbb7ed8cf2bea9b74c21bb6
    certainty: static
edges: []
review:
  - at: 2026-12-16
    by: agent
    action: create
    note: "KF-D spec-first: 9 BROKER_TOOLS ListToolSpecs never ported and never
      excluded in any record; user ruling Q3 authorizes port. Plan Task 1."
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
    note: "KF-D closed 2026-12-16: 9 BROKER_TOOLS ported verbatim → new module
      bawan/market_data/market/broker.py (commit 45f0ff2); live smoke 9/9 green
      with drift findings recorded (t187ap01, t187ap18 formatter fields vs live
      keys — reference-identical, record only); probe 211 tools zero-warning.
      Report bawan-mcp/bawan/followup-ksection-report-D.md."
  - at: 2026-12-16
    by: agent
    action: create
    note: "KF-D spec-first: 9 BROKER_TOOLS ListToolSpecs never ported and never
      excluded in any record; user ruling Q3 authorizes port. Plan Task 1."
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
    note: "KF-D closed 2026-12-16: 9 BROKER_TOOLS ported verbatim → new module
      bawan/market_data/market/broker.py (commit 45f0ff2); live smoke 9/9 green
      with drift findings recorded (t187ap01, t187ap18 formatter fields vs live
      keys — reference-identical, record only); probe 211 tools zero-warning.
      Report bawan-mcp/bawan/followup-ksection-report-D.md."
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

