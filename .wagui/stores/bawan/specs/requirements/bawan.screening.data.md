---
id: bawan.screening.data
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Screening Snapshots
sources:
  - path: bawan-mcp/bawan/screening/data.py
    startLine: 209
    endLine: 261
    digest: sha256:9da0e0d4c181206073de1f53b89c1b835a7345d19bbef98257a64305f65eeec4
    certainty: static
  - path: bawan-mcp/bawan/screening/data.py
    startLine: 178
    endLine: 206
    digest: sha256:64ea8ca32dca6b635c5c1f60b6dd5dc1c8372d4f396e8788f3c73dce4d562390
    certainty: static
  - path: bawan-mcp/bawan/screening/data.py
    startLine: 142
    endLine: 175
    digest: sha256:f25c42e20406ea53575676ddce8f3b9dda235a3add0069969423c13af535d7ad
    certainty: static
  - path: bawan-mcp/bawan/screening/data.py
    startLine: 91
    endLine: 139
    digest: sha256:c5c3606121eb2f702a5588c0149ccbfc0547506a3c1e1d198eb33955b0185157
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

WHEN read_by_criteria is called, THE SCREENING DATA LAYER SHALL return up to limit rows from the latest bullish snapshot whose non-None criteria fields are all satisfied (AND-ed): minimum combined score, minimum momentum score (NULL momentum excluded), maximum price, and minimum volume checked against indicators["volume"] fail-closed — rows missing the volume indicator are excluded when min_volume is set — applying the filters in Python because the JSON indicator blob's query syntax is dialect-specific; WHEN read_latest_all is called, THE SCREENING DATA LAYER SHALL return the latest snapshot for each of the three screens independently — each from its own latest date_analyzed, score-descending, empty when a screen has no rows — with AllScreeningResults.date_analyzed left unset since one date cannot represent three independently-dated snapshots; WHEN read_top is called, THE SCREENING DATA LAYER SHALL return up to limit rows from the screen's latest date_analyzed ordered by combined_score descending, applying optional minimum combined-score and minimum momentum-score filters — where the momentum filter also excludes NULL momentum_score rows — and an empty list when the screen has no rows; WHEN replace_screen_snapshot is called for a screen and run date, THE SCREENING DATA LAYER SHALL delete all existing rows for that screen/date and insert the given rows fresh — idempotently, so repeated calls never grow the row count — and return the inserted count (0 for an empty list). The persisted date_analyzed is always the run date, not each row's own possibly-lagged bar date.

Derives from maverick.screening.data.read-by-criteria, maverick.screening.data.read-latest-all, maverick.screening.data.read-top, maverick.screening.data.replace-screen-snapshot