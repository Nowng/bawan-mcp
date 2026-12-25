---
id: bawan.macro.sync.fetch
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Fetch raw payloads over HTTP
sources:
  - path: bawan-mcp/bawan/macro/sync.py
    startLine: 91
    endLine: 94
    digest: sha256:2575321fed4d77034533d03025ba082f36f36f9afcfc4af7629f1d0b44dcc55a
    certainty: static
edges: []
review:
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
---

Performs an HTTP GET with the module User-Agent header, optional TLS verification (default enabled) and timeout (default 120 seconds), following redirects; raises on non-2xx status and returns the raw response bytes.