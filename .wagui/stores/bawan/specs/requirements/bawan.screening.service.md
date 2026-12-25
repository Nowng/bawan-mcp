---
id: bawan.screening.service
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Screening Service
sources:
  - path: bawan-mcp/bawan/screening/service.py
    startLine: 191
    endLine: 221
    digest: sha256:5c09b306db2c2ca46c975b74618de387bffab36991a196dda7ce7e17e0c334c7
    certainty: static
  - path: bawan-mcp/bawan/screening/service.py
    startLine: 168
    endLine: 175
    digest: sha256:4d97c1b6aacb1bded04fe2e74c09d4f05b8756bb8fd8de22c98513283c8df1e7
    certainty: static
  - path: bawan-mcp/bawan/screening/service.py
    startLine: 137
    endLine: 149
    digest: sha256:e0f1fed481fdc30858badee3636548239e91cebdc39eca13d834d6911be57312
    certainty: static
  - path: bawan-mcp/bawan/screening/service.py
    startLine: 123
    endLine: 135
    digest: sha256:d568d7659f0d67c806bf5a1fdce2bc0dbc4355fd385552f06c2f6ffd9f8517c1
    certainty: static
  - path: bawan-mcp/bawan/screening/service.py
    startLine: 177
    endLine: 187
    digest: sha256:3b502bbe433ded9e12440e14e6e9df3e458a10cffb5313f43894d5d5cba3b4b4
    certainty: static
  - path: bawan-mcp/bawan/screening/service.py
    startLine: 151
    endLine: 166
    digest: sha256:21940c2ca677c963c657c96a72dff23913b70fdcad3a73827fc2977120da54bb
    certainty: static
  - path: bawan-mcp/bawan/screening/service.py
    startLine: 261
    endLine: 288
    digest: sha256:16b2605e3c917eb952de43fad02a6a07cc1e0193dd2452c833c7c5c881f89524
    certainty: static
  - path: bawan-mcp/bawan/screening/service.py
    startLine: 296
    endLine: 297
    digest: sha256:b32bdfa34b5703eafd7163f04ba249539024f6e4261887585cfadaa3850a19bd
    certainty: static
  - path: bawan-mcp/bawan/screening/service.py
    startLine: 290
    endLine: 294
    digest: sha256:9304e0682d25c3adc08ff8462672c4996a0009d821c8ff2324d62bcfa58b8919
    certainty: static
  - path: bawan-mcp/bawan/screening/service.py
    startLine: 223
    endLine: 259
    digest: sha256:9f62d1314bf872e3d6405454ab6a5b7d0a5eaad8a01a3dbc174d99767221220c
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

WHEN a sweep needs price history, THE SCREENING SERVICE SHALL fetch each symbol's history exactly once over a trailing 400-calendar-day window with at most 4 concurrent fetches, keep the frames whose fetch succeeded, log a warning and count as failed every symbol whose fetch raised, and return the frames plus the failure count; WHEN get_all is called, THE SCREENING SERVICE SHALL ensure the schema exists and return the independently-dated latest snapshot of each screen via data.read_latest_all in a read-only session; WHEN get_bearish is called, THE SCREENING SERVICE SHALL ensure the schema exists, clamp the limit, and return up to that many rows from the latest bearish snapshot via data.read_top in a read-only session, applying the optional minimum combined-score filter; WHEN get_bullish is called, THE SCREENING SERVICE SHALL ensure the schema exists, clamp the limit, and return up to that many rows from the latest bullish snapshot via data.read_top in a read-only session, applying the optional minimum combined-score filter; WHEN get_by_criteria is called, THE SCREENING SERVICE SHALL ensure the schema exists, clamp the limit, and return up to that many rows from the latest bullish snapshot matching the given ScreeningCriteria via data.read_by_criteria in a read-only session; WHEN get_supply_demand is called, THE SCREENING SERVICE SHALL ensure the schema exists, clamp the limit, and return up to that many rows from the latest supply_demand snapshot via data.read_top in a read-only session, applying the optional minimum momentum-score filter; IF a sweep fetched zero symbols successfully, THEN THE SCREENING SERVICE SHALL skip the destructive replace_screen_snapshot call and log a warning preserving whatever snapshot was already persisted — writing zero rows for today would otherwise wipe a prior good snapshot dated today; WHEN run_all_screens is called, THE SCREENING SERVICE SHALL run one sweep over bullish, bearish, and supply_demand sharing a single universe fetch, returning a dict of ScreenRun keyed by screen; WHEN run_screen is called, THE SCREENING SERVICE SHALL raise ValueError for an unknown screen name, otherwise run a single-screen sweep and return that screen's ScreenRun; WHEN _run_sweep is called for a tuple of screens, THE SCREENING SERVICE SHALL ensure the schema, resolve the universe (capped at settings.universe_max), fetch every symbol's history once, score each requested rubric against every frame off the event loop, persist each screen's snapshot through _persist_if_safe against the same successful-fetch count, and return per-screen ScreenRun counts (screened, qualified, failed, date, duration) sharing one sweep start time.

Derives from maverick.screening.service.fetch-universe, maverick.screening.service.get-all, maverick.screening.service.get-bearish, maverick.screening.service.get-bullish, maverick.screening.service.get-by-criteria, maverick.screening.service.get-supply-demand, maverick.screening.service.persist-if-safe, maverick.screening.service.run-all-screens, maverick.screening.service.run-screen, maverick.screening.service.run-sweep