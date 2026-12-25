---
id: bawan.marketdata.company-listing
type: requirement
ears: state
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Company Listing
sources:
  - path: bawan-mcp/bawan/market_data/company/listing.py
    startLine: 49
    endLine: 61
    digest: sha256:b3535aa7de561d1c716980ee20ef527840f89426f987ba119d156d8cda6cf9f9
    certainty: static
  - path: bawan-mcp/bawan/market_data/company/listing.py
    startLine: 99
    endLine: 103
    digest: sha256:036da4ffd2ba8a7398988f7df517e53b9f3c02aeff0cefe6c8a0bbb32a8322e7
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

WHILE a /company/applylistingLocal row is served under shifted keys (its ApplicationDate holds a company name rather than a date), THE BAWAN SERVER SHALL remap the nine served columns to their true columns, blank the regulator-approval ListingDate column absent from this layout, and pass already-correct rows through unchanged; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the company listing tools (foreign and local listing applications, recently listed companies, suspended companies) via the list-tool factory.

Derives from twsemcp.tools.company.listing.normalize-local-application, twsemcp.tools.company.listing.register-tools