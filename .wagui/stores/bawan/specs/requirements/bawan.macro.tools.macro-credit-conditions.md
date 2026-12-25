---
id: bawan.macro.tools.macro-credit-conditions
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Report the credit-conditions dashboard
sources:
  - path: bawan-mcp/bawan/macro/tools.py
    startLine: 260
    endLine: 270
    digest: sha256:28fc581240dcbc791a913c0a90f2e3841b967b4099d42adf1d605fea1288ebcd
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

WHEN a caller requests credit conditions, THE CREDIT CONDITIONS TOOL SHALL return a dashboard of loan, consumer-loan, mortgage, M1B, and M2 year-over-year growth plus settlement-deposit contribution, with credit_expanding and credit_overheating flags as structured evidence.