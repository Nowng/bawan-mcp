---
id: bawan.portfolio.service-watchlist
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Portfolio Watchlist Service
sources:
  - path: bawan-mcp/bawan/portfolio/service_watchlist.py
    startLine: 77
    endLine: 92
    digest: sha256:1f4033799d535db3b3bc961692ce1eba3994dd74e8bda8db29fbde8e1229b5d6
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service_watchlist.py
    startLine: 149
    endLine: 176
    digest: sha256:9f7852d1bc80a0e7ab559fa2dff83789edb65536e63a3295d4533a876dc0d760
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service_watchlist.py
    startLine: 189
    endLine: 190
    digest: sha256:d945fa39d65516908d4c9631777d905afe2fe1639d73c029103c955ec9fddb88
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service_watchlist.py
    startLine: 113
    endLine: 137
    digest: sha256:0ae8181585bde5b71826f55e213a80cd592e998e892475c3bb75a044358506d5
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service_watchlist.py
    startLine: 186
    endLine: 187
    digest: sha256:46ba0fcc39ea1a14d446b999c0753af524b6937618cfd9681d2d3e036e119439
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service_watchlist.py
    startLine: 95
    endLine: 110
    digest: sha256:55964f3da1121ef9641cd966f15b01389c4d1f27df5a98512e2f9d61f7ca81cf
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

WHEN a symbol is added to a watchlist, THE WATCHLIST SERVICE SHALL raise a ValueError when the watchlist does not exist, otherwise insert the item with optional notes inside a write session and return the item payload; WHEN a watchlist brief is requested, THE WATCHLIST SERVICE SHALL raise a ValueError when the watchlist does not exist, read its items, fetch live quotes, and RETURN a brief pairing each symbol with its days-on-watchlist, notes, and current price (None when the quote failed), plus the item count; WHEN a watchlist is created, THE WATCHLIST SERVICE SHALL ensure the schema exists and persist a new watchlist with the given name and optional description inside a write session, returning its payload; WHEN watchlist quotes are fetched, THE WATCHLIST SERVICE SHALL fetch them concurrently under a semaphore capped at 4 and RETURN a float-valued price map; a failed quote is logged and simply absent from the result, never fatal (floats suffice because watchlist items carry no cost basis); WHEN watchlists are listed, THE WATCHLIST SERVICE SHALL ensure the schema exists and return every watchlist payload read in a read-only session scope; WHEN a symbol is removed from a watchlist, THE WATCHLIST SERVICE SHALL raise a ValueError when the watchlist does not exist, delete the item inside a write session, and RETURN a WatchlistRemoveResult reporting the uppercased symbol and whether a row was actually removed.

Derives from maverick.maverick.portfolio.service-watchlist.add-item, maverick.maverick.portfolio.service-watchlist.brief, maverick.maverick.portfolio.service-watchlist.create-watchlist, maverick.maverick.portfolio.service-watchlist.fetch-quote-prices, maverick.maverick.portfolio.service-watchlist.list-watchlists, maverick.maverick.portfolio.service-watchlist.remove-item