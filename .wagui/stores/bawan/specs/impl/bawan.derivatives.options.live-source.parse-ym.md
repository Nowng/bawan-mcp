---
id: bawan.derivatives.options.live-source.parse-ym
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Parse year and month from a contract-month string
sources:
  - path: bawan-mcp/bawan/derivatives/options/live_source.py
    startLine: 123
    endLine: 127
    digest: sha256:59b47df049cc490beed03a7e1e7e5dfb58b560face60914f908d8f548b89fc32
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

Extracts the year and month integers from a YYYYMM contract-month string, ignoring non-digit characters; raises ValueError when fewer than six digits are present.