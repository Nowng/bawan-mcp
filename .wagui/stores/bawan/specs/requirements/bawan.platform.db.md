---
id: bawan.platform.db
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Database Layer
sources:
  - path: bawan-mcp/bawan/platform/db.py
    startLine: 473
    endLine: 485
    digest: sha256:70f4a752853e976153de0a80c7a6c22113a72d843685b0739512d1da4379d9ae
    certainty: static
  - path: bawan-mcp/bawan/platform/db.py
    startLine: 236
    endLine: 279
    digest: sha256:c8cde4279728caf2d6f867bc0c4b63fd50beb24e23c9658a73839b6cba16c472
    certainty: static
  - path: bawan-mcp/bawan/platform/db.py
    startLine: 204
    endLine: 212
    digest: sha256:d29f224bf26c2583cc5bde01b50ca14bd5ee6d6f9a75aa8a82cf8b2da4a4afce
    certainty: static
  - path: bawan-mcp/bawan/platform/db.py
    startLine: 224
    endLine: 233
    digest: sha256:631bcdcefc16600448cb47f63ecbf5af26e08d2649603de123ac494ddf96afb3
    certainty: static
  - path: bawan-mcp/bawan/platform/db.py
    startLine: 337
    endLine: 429
    digest: sha256:315c5331a2aa7f412509527b31b0083896e9ea17777e14fa708dc4944e3c2db6
    certainty: static
  - path: bawan-mcp/bawan/platform/db.py
    startLine: 458
    endLine: 469
    digest: sha256:b8bb325a01e397c764ffe7540249c519be4de705a4faf852f7981d1f6630fc19
    certainty: static
  - path: bawan-mcp/bawan/platform/db.py
    startLine: 433
    endLine: 454
    digest: sha256:84152bcd6de1a175c29a93862599cabef0a8d21fa859171024b8260d09777781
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
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN an async session scope runs, THE DATABASE LAYER SHALL commit on success, roll back and re-raise on exception, and always close the async session; WHEN an async engine is built from database settings, THE DATABASE LAYER SHALL first rewrite the URL to the async driver (sqlite+aiosqlite or postgresql+asyncpg) and then mirror the sync engine policy: async serialized StaticPool for memory SQLite, NullPool for file SQLite with check_same_thread disabled, foreign-key enforcement, and a tuned pool or NullPool for Postgres; WHEN a sync engine is built from database settings, THE DATABASE LAYER SHALL use a serialized StaticPool for memory SQLite and NullPool for file SQLite with check_same_thread disabled, enable SQLite foreign keys, and otherwise create a QueuePool tuned from the settings for Postgres (adding connect and statement timeouts) or a NullPool when pooling is disabled; WHEN a SQLite connection is opened on an engine built by this module, THE DATABASE LAYER SHALL execute PRAGMA foreign_keys=ON on that connection; the listener is registered per-engine, never at the Engine class level, so engines built elsewhere are unaffected; WHEN schema creation is requested for an engine and metadata, THE DATABASE LAYER SHALL lazily create missing tables and add missing plain nullable columns exactly once per (engine, table set), skipping non-nullable or constrained columns with a warning and isolating each ALTER so a migration race cannot block startup, and RETURN True if any DDL was executed or False when the schema was already known present; WHEN a read-only session scope runs, THE DATABASE LAYER SHALL never commit, roll back and re-raise on exception, and always close the session; WHEN a session scope runs, THE DATABASE LAYER SHALL commit on success, roll back and re-raise on exception, and always close the session; when sqlite_immediate is requested on SQLite it SHALL reserve the writer with BEGIN IMMEDIATE before any reads.

Derives from maverick.platform.db.async-session-scope, maverick.platform.db.create-async-engine-from-settings, maverick.platform.db.create-engine-from-settings, maverick.platform.db.enable-sqlite-foreign-keys, maverick.platform.db.ensure-schema, maverick.platform.db.read-only-session-scope, maverick.platform.db.session-scope