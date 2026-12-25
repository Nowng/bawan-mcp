---
id: bawan.platform.config
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Platform Configuration
sources:
  - path: bawan-mcp/bawan/platform/config.py
    startLine: 154
    endLine: 156
    digest: sha256:391b1cac0edfcb065b5c00144e32a37d23718d4fbe458eb4d67dccdbd4f519d7
    certainty: static
  - path: bawan-mcp/bawan/platform/config.py
    startLine: 60
    endLine: 69
    digest: sha256:e4abf46908e517c71b958fbe9c78f2cdce118d2339078f8ff5c512c052302004
    certainty: static
  - path: bawan-mcp/bawan/platform/config.py
    startLine: 72
    endLine: 79
    digest: sha256:a5186675baf1ad7501ed79fdc0b6c1e4665aed52a28a563da69531bec37d0cb0
    certainty: static
  - path: bawan-mcp/bawan/platform/config.py
    startLine: 82
    endLine: 84
    digest: sha256:aee00e8effd9a1f81d9c12bee559fa7e0b017d6392ccb97c5557996d3d074a8e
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

WHEN a component requests platform settings, THE PLATFORM CONFIG SHALL return the process-wide cached settings singleton, building it from the environment on first access; WHEN database settings are resolved, THE PLATFORM CONFIG SHALL use in-memory SQLite in CI environments, otherwise the DATABASE_URL or POSTGRES_URL environment variable, and finally a file-based SQLite database as the last resort; WHEN pool settings are resolved, THE PLATFORM CONFIG SHALL take DB_POOL_MAX_OVERFLOW, falling back to DB_MAX_OVERFLOW, and otherwise default to 10; WHEN Redis settings are resolved, THE PLATFORM CONFIG SHALL wrap the REDIS_PASSWORD environment variable in a SecretStr, or return None when it is unset.

Derives from maverick.platform.config.get-platform-settings, maverick.platform.config.resolve-database-url, maverick.platform.config.resolve-pool-max-overflow, maverick.platform.config.resolve-redis-password