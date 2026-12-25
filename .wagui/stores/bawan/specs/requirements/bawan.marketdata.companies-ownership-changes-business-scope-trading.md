---
id: bawan.marketdata.companies-ownership-changes-business-scope-trading
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Companies Ownership Changes Business Scope Trading
sources:
  - path: bawan-mcp/bawan/market_data/company/basic_info.py
    startLine: 73
    endLine: 78
    digest: sha256:3d787d4fbf9f4f806554d6b45a1e5ca81ffaeb9846361adc3bfcf24cb83b4a0e
    certainty: static
edges: []
review:
  - at: 2026-12-15
    by: agent
    action: create
    note: "K-section closeout port: TWSE OpenAPI list tool /opendata/t187ap27_L
      (ListToolSpec basic_info.py:71-77), deferred by P3e ruling R1; spec-first
      authoring per followup-ksection-impl-map KF-C1."
  - at: 2026-12-16
    by: sensei
    action: transition
    note: "Human confirmation gate KF-C1: user approved 15 K-section specs and
      authorized KF-C2 (准進 KF-C2); verify_citations 15/15 pass."
  - at: 2026-12-15
    by: agent
    action: create
    note: "K-section closeout port: TWSE OpenAPI list tool /opendata/t187ap27_L
      (ListToolSpec basic_info.py:71-77), deferred by P3e ruling R1; spec-first
      authoring per followup-ksection-impl-map KF-C1."
  - at: 2026-12-16
    by: sensei
    action: transition
    note: "Human confirmation gate KF-C1: user approved 15 K-section specs and
      authorized KF-C2 (准進 KF-C2); verify_citations 15/15 pass."
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN a caller requests the companies with an ownership change whose business scope changed materially and that were flagged as changed-trading companies (endpoint /opendata/t187ap27_L; limit/offset paging), THE BAWAN SERVER SHALL fetch the feed through the list tool factory, paginate the result, and RETURN one line per company formatted with its name, code, and trading-change start date; IF the feed returns no rows the factory SHALL return its empty-data message. K-section closeout port: TWSE OpenAPI list tool deferred by P3e ruling R1. Source block: ListToolSpec entry at basic_info.py:71-77.