---
id: bawan.research-loop.service.ledger-service
type: requirement
ears: ubiquitous
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Experiment ledger CRUD domain service
sources:
  - path: bawan-mcp/bawan/research_loop/service.py
    startLine: 59
    endLine: 201
    digest: sha256:07396fc7df92d4346c2eac31f294a49b31d5efcad5835bc63f876e5e5bcdcd6f
    certainty: static
edges: []
review:
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
---

THE LEDGER SERVICE SHALL provide create, list, update, record_finding, and get_summary operations over the research experiment and finding tables, ensuring the ledger schema exists before each operation and enforcing the signature-dedup contract on create.