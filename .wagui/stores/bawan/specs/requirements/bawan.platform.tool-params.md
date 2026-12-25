---
id: bawan.platform.tool-params
type: requirement
ears: unwanted
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Require date arguments to name real days
sources:
  - path: bawan-mcp/bawan/platform/params.py
    startLine: 21
    endLine: 28
    digest: sha256:79426737c135b9d26b553abb64c76ae6b49e7cdae6fe0bfc3e23f51071e28331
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
---

IF a date argument matches the eight-digit pattern but does not name an existing Gregorian calendar day, THEN THE BAWAN CALENDAR-DATE VALIDATOR SHALL reject it with 日期不存在, since the pattern alone admits impossible values like 20261301; empty values (TradingDate's default) pass through unchanged.

Derives from twsemcp.toolkit.params.calendar-date