---
id: bawan.portfolio.service-journal
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Portfolio Journal Service
sources:
  - path: bawan-mcp/bawan/portfolio/service_journal.py
    startLine: 110
    endLine: 143
    digest: sha256:23e2339ab62d7a6d8d3f4766da4753950e3c88d9c61ec107c8672b5d4f7ea6d2
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service_journal.py
    startLine: 145
    endLine: 199
    digest: sha256:bdb13778ca365c4d610783a4f72448a0bd6740377f549dcaeefcb47e46d7df00
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service_journal.py
    startLine: 320
    endLine: 327
    digest: sha256:ea8a31cc02ba87185bc1a12c9f3bf9e8c74af2197a3e25d8ce0c681d00af1fac
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service_journal.py
    startLine: 309
    endLine: 318
    digest: sha256:c4d974cce8840129aeb72dbc3041b616636a43fe84b78d604c18ccd2a51d333f
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service_journal.py
    startLine: 281
    endLine: 288
    digest: sha256:b2de07f62facbd0fd5e77250bded5ae8701953100bc005621d52ea711ff0c278
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service_journal.py
    startLine: 262
    endLine: 279
    digest: sha256:450bbbb40de22cae3e1ed269d16f9de73217ce3b6548666965e40a2d08b86b56
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service_journal.py
    startLine: 203
    endLine: 258
    digest: sha256:06c536d0ed2d0c0de732bed090fe7d67c97d23344d7283b1508d565378547e34
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service_journal.py
    startLine: 290
    endLine: 307
    digest: sha256:68fcf6eafedc28939d4855ce316c99c5788a8ea0083f232922b3e1435dbd3eba
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service_journal.py
    startLine: 66
    endLine: 68
    digest: sha256:63861c58453487ef8de8edcd1b2930416a539acf743622c7ed3ce15a8d01dbb6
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

WHEN a trade is journaled, THE JOURNAL SERVICE SHALL reject sides other than long/short, require finite positive entry price and shares, resolve the entry date as UTC, and insert the entry via the journal layer, returning the stored payload; WHEN a trade is closed, THE JOURNAL SERVICE SHALL require a finite positive exit price, reject missing or already-closed entries and exit dates preceding entry dates, compute side-aware Decimal P&L quantized to cents, merge new notes onto existing ones, persist the close, then recompute each tagged strategy's performance (log-and-continue on recompute failure); WHEN strategies are compared, THE JOURNAL SERVICE SHALL return every stored strategy-performance payload in its ranked order from a read-only scope; WHEN strategy performance is requested for a tag, THE JOURNAL SERVICE SHALL return the stored aggregate payload from a read-only scope, or None when the strategy has never been computed; WHEN a journal entry is fetched by id, THE JOURNAL SERVICE SHALL return its payload from a read-only scope, or None when no entry with that id exists; WHEN trades are listed, THE JOURNAL SERVICE SHALL read symbol/status-filtered entries in a read-only scope, apply an in-memory strategy-tag filter when given, and truncate the result to the requested limit or the configured journal_list_default_limit; WHEN a strategy's performance is recomputed, THE JOURNAL SERVICE SHALL re-aggregate from scratch over every closed trade tagged with the strategy — win/loss counts and P&L totals, average win/loss, expectancy from win and loss rates, and profit factor (infinite when there are wins but no losses, else 0.0) — all in Decimal quantized to cents, and upsert the result under period 'all_time'; WHEN a trade is reviewed, THE JOURNAL SERVICE SHALL return the full entry plus a side-aware pnl_pct (percent gain/loss versus entry price, quantized to cents), leaving pnl_pct None unless the trade has an exit price and entry price; missing entries yield None; IF a named monetary or share value is not finite or is not greater than zero, THEN THE JOURNAL SERVICE SHALL raise a ValueError naming the field.

Derives from maverick.maverick.portfolio.service-journal.add-trade, maverick.maverick.portfolio.service-journal.close-trade, maverick.maverick.portfolio.service-journal.compare-strategies, maverick.maverick.portfolio.service-journal.get-strategy-performance, maverick.maverick.portfolio.service-journal.get-trade, maverick.maverick.portfolio.service-journal.list-trades, maverick.maverick.portfolio.service-journal.recompute-strategy, maverick.maverick.portfolio.service-journal.review-trade, maverick.maverick.portfolio.service-journal.validate-positive