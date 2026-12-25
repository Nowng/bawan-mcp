---
id: bawan.derivatives-options-service.t-years
type: requirement
ears: unwanted
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Compute time to expiry in years
sources:
  - path: bawan-mcp/bawan/derivatives/options/service.py
    startLine: 234
    endLine: 238
    digest: sha256:8ca23fe1b3ac9841cd28ddb6a9def158fcfa4f9a3feaf9a96a4de0077cabea90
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

THE OPTIONS SERVICE SHALL return the calendar-day/365 time to expiry in years from expiry and as_of (defaulting to today), and IF expiry or as_of is invalid, THEN raise a ValueError with an invalid-expiry message.