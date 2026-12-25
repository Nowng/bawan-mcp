---
id: bawan.platform.server-app
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: "Entry point: parse, load env, build, and run server"
sources:
  - path: bawan-mcp/bawan/platform/app.py
    startLine: 21
    endLine: 25
    digest: sha256:4c032983045c749cbf6e7962bed428ea80a04042868b4a476ac9681034a3168d
    certainty: static
  - path: bawan-mcp/bawan/platform/app.py
    startLine: 21
    endLine: 25
    digest: sha256:4c032983045c749cbf6e7962bed428ea80a04042868b4a476ac9681034a3168d
    certainty: static
  - path: bawan-mcp/bawan/platform/app.py
    startLine: 21
    endLine: 25
    digest: sha256:4c032983045c749cbf6e7962bed428ea80a04042868b4a476ac9681034a3168d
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

WHEN the process starts, THE BAWAN CLI SHALL parse args — --transport restricted to stdio (default, for Claude Desktop) or http, plus --host (default 127.0.0.1) and --port (default 8003, the legacy server's own default since PlatformSettings has no server-port field) applying only to the http transport — load a .env file anchored at the current working directory (find_dotenv(usecwd=True)) into the process environment without overriding real environment variables (an explicitly set DATABASE_URL still wins, and a missing .env is a silent no-op), set up logging, and build the assembled server; IF the build fails (invalid settings, bad DATABASE_URL), THEN it SHALL log the error, print a one-line startup-failure message to stderr, and exit non-zero (SystemExit(1)) instead of a raw traceback, then run the server on stdio or on streamable HTTP at the given host and port.

Derives from maverick.server.app.load-env-file, maverick.server.app.main, maverick.server.app.parse-args