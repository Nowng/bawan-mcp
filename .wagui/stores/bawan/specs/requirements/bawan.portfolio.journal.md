---
id: bawan.portfolio.journal
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Trade Journal
sources:
  - path: bawan-mcp/bawan/portfolio/journal.py
    startLine: 139
    endLine: 171
    digest: sha256:53fa9d4aa4b2cd4eaeca2f6272a954995a100d26eaa0cb3e4701d0c6f0bcd9f9
    certainty: static
  - path: bawan-mcp/bawan/portfolio/journal.py
    startLine: 224
    endLine: 230
    digest: sha256:9725f75ba95870d64ecd01c6845873e43c49fad6c9afb1333748b69b45dd088f
    certainty: static
  - path: bawan-mcp/bawan/portfolio/journal.py
    startLine: 300
    endLine: 308
    digest: sha256:bcffc03954bd5571387624f4dddfecd3db692a979656b716cac7db484724b369
    certainty: static
  - path: bawan-mcp/bawan/portfolio/journal.py
    startLine: 291
    endLine: 297
    digest: sha256:039585963ff619deafffb7c3a901413e6c1b01125ca5f0ac8f7cf8c517ef6cca
    certainty: static
  - path: bawan-mcp/bawan/portfolio/journal.py
    startLine: 174
    endLine: 179
    digest: sha256:e9447032b0fed938d605783781ba66b0ac17ce5414494d946731ae05dca7a0d5
    certainty: static
  - path: bawan-mcp/bawan/portfolio/journal.py
    startLine: 208
    endLine: 221
    digest: sha256:1b6f35059269f47f7f578368afaa56a88ca86a23e6d46f0cd4cdfa614f7b235a
    certainty: static
  - path: bawan-mcp/bawan/portfolio/journal.py
    startLine: 182
    endLine: 205
    digest: sha256:eafd7170153ebfef70280bc649824d650c6a6776c00fa510370cc16e9f0418b6
    certainty: static
  - path: bawan-mcp/bawan/portfolio/journal.py
    startLine: 247
    endLine: 288
    digest: sha256:005765e4d9b694003b2da406ecb6c4b8505e6d93e295bd079fa2fe2fb20d45dd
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

WHEN a new trade is inserted, THE JOURNAL STORAGE SHALL persist it with the symbol uppercased and the side lowercased, status set to 'open', and RETURN the stored entry as a payload; WHEN strategy performance is recomputed, THE JOURNAL STORAGE SHALL return every closed journal entry, leaving tag filtering to the caller; WHEN strategies are compared, THE JOURNAL STORAGE SHALL return every strategy's performance row ranked by expectancy descending; WHEN performance is looked up by strategy tag, THE JOURNAL STORAGE SHALL return the stored payload, or None when the tag has no row; WHEN a journal entry is looked up by primary key, THE JOURNAL STORAGE SHALL return the entry payload, or None when no such entry exists; WHEN trades are queried by optional symbol (uppercased) and status, THE JOURNAL STORAGE SHALL return matching entries ordered newest entry date first, leaving limit slicing and strategy-tag filtering to the caller in Python; WHEN an entry is closed, THE JOURNAL STORAGE SHALL write the caller-provided exit price, exit date, P&L, and notes, set the entry status to 'closed', and RETURN the updated entry payload; validation of existence and open status is the caller's job; WHEN aggregated performance is recorded for a strategy tag, THE JOURNAL STORAGE SHALL insert a new row or update the existing one for that unique tag and RETURN the stored payload.

Derives from maverick.maverick.portfolio.journal.insert-trade, maverick.maverick.portfolio.journal.read-closed-trades, maverick.maverick.portfolio.journal.read-strategy-performance-ranked, maverick.maverick.portfolio.journal.read-strategy-performance, maverick.maverick.portfolio.journal.read-trade, maverick.maverick.portfolio.journal.read-trades, maverick.maverick.portfolio.journal.update-trade-close, maverick.maverick.portfolio.journal.upsert-strategy-performance