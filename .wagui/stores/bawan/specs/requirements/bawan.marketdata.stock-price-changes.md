---
id: bawan.marketdata.stock-price-changes
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Stock Price Changes
sources:
  - path: bawan-mcp/bawan/market_data/trading/market.py
    startLine: 113
    endLine: 359
    digest: sha256:bb021234857ad5788b51dbf43f0d635bdacfb2fa20fb099179f5e7fbc97dfac9
    certainty: static
edges: []
review:
  - at: 2026-12-15
    by: agent
    action: create
    note: "K-section closeout port: TWSE OpenAPI list tool /exchangeReport/TWT84U
      (ListToolSpec market.py:105-111), deferred by P3e ruling R1; spec-first
      authoring per followup-ksection-impl-map KF-C1."
  - at: 2026-12-16
    by: sensei
    action: transition
    note: "Human confirmation gate KF-C1: user approved 15 K-section specs and
      authorized KF-C2 (准進 KF-C2); verify_citations 15/15 pass."
  - at: 2026-12-15
    by: agent
    action: create
    note: "K-section closeout port: TWSE OpenAPI list tool /exchangeReport/TWT84U
      (ListToolSpec market.py:105-111), deferred by P3e ruling R1; spec-first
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

WHEN a caller requests the daily price-change limits of listed stocks (endpoint /exchangeReport/TWT84U; optional stock-name keyword filter; limit/offset paging), THE BAWAN SERVER SHALL fetch the feed through the list tool factory, apply the stock-name keyword filter when provided, paginate the result, and RETURN one line per stock formatted with its name, code, today's limit-up price, and today's limit-down price; IF the feed returns no rows the factory SHALL return its empty-data message. K-section closeout port: TWSE OpenAPI list tool deferred by P3e ruling R1. Source block: ListToolSpec entry at market.py:105-111.