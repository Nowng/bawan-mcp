---
id: bawan.portfolio.watchlist
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Watchlist Management
sources:
  - path: bawan-mcp/bawan/portfolio/watchlist.py
    startLine: 150
    endLine: 177
    digest: sha256:3f83515ad310d995223ed845c76f10b0eecfe00e10954f7c7584aae81c959abe
    certainty: static
  - path: bawan-mcp/bawan/portfolio/watchlist.py
    startLine: 122
    endLine: 147
    digest: sha256:450a002cb27d0c0ea949b85e4f67a7d5b8f0bc4fbe12f614393a18d67954ce39
    certainty: static
  - path: bawan-mcp/bawan/portfolio/watchlist.py
    startLine: 217
    endLine: 220
    digest: sha256:9cc91afa34e5f327f2c559031c93b24f0e0f78c6387da699aa45f62067684e99
    certainty: static
  - path: bawan-mcp/bawan/portfolio/watchlist.py
    startLine: 205
    endLine: 214
    digest: sha256:ba3ab871b305e4a7af75ff81870ec758f8c409917d44d5db00eb428c97fa2ffb
    certainty: static
  - path: bawan-mcp/bawan/portfolio/watchlist.py
    startLine: 180
    endLine: 192
    digest: sha256:d23411776e6509d7b2a145064dc6b6a4b9c3788323c5619fa03862b202954d81
    certainty: static
  - path: bawan-mcp/bawan/portfolio/watchlist.py
    startLine: 223
    endLine: 229
    digest: sha256:c104ed6d4e15a20bf132c923cf32c799414e1f251d3973137d696941f8180c6c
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

WHEN an item is added, THE WATCHLIST STORE SHALL uppercase the symbol (matching legacy), stamp added_at with the current UTC time, and insert the row with NO existence check on watchlist_id and NO (watchlist_id, symbol) dedup — repeat calls for the same symbol create additional rows, faithful shipped legacy semantics — returning a WatchlistItemPayload with the inserted id and ISO-formatted added_at; WHEN a watchlist is created, THE WATCHLIST STORE SHALL insert the row inside a savepoint so an IntegrityError rolls back only that insert, and — WHEN the failure is a genuine duplicate (a row with that name now exists, matching legacy's unique watchlists.name) — raise ValueError('Watchlist name <name> already exists'); any other integrity failure (e.g. NOT NULL violation) must propagate unchanged rather than be mislabeled as a duplicate; on success return a WatchlistPayload with the inserted id; WHEN watchlists are listed, THE WATCHLIST STORE SHALL select every watchlists row ordered by id, giving a deterministic creation order, and map each to a WatchlistPayload(id, name, description); WHEN items are read for a watchlist id, THE WATCHLIST STORE SHALL return every matching row ordered by insertion (id) as item payloads; an unknown watchlist_id yields an empty list rather than an error, matching legacy's lack of an existence check before reads; WHEN an item is removed, THE WATCHLIST STORE SHALL delete EVERY row matching (watchlist_id, symbol.upper()) — there is no unique constraint so this can remove several duplicate rows at once — and RETURN whether any row was actually deleted, deviating from legacy's blind success report to match data.py's delete_position convention; WHEN existence is checked for a watchlist id, THE WATCHLIST STORE SHALL select watchlists.id for that id and return True only when a row exists, else False.

Derives from maverick.maverick.portfolio.watchlist.add-item, maverick.maverick.portfolio.watchlist.create-watchlist, maverick.maverick.portfolio.watchlist.list-watchlists, maverick.maverick.portfolio.watchlist.read-items, maverick.maverick.portfolio.watchlist.remove-item, maverick.maverick.portfolio.watchlist.watchlist-exists