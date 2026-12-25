---
id: bawan.platform.api-client
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Fetch and normalize upstream market data
sources:
  - path: bawan-mcp/bawan/platform/api_client.py
    startLine: 359
    endLine: 386
    digest: sha256:3919e5683bedd3fe796f914f8d3e8ea437ccaf0cb5f75ba3f5d1611ddea0cdca
    certainty: static
  - path: bawan-mcp/bawan/platform/api_client.py
    startLine: 297
    endLine: 316
    digest: sha256:cbf8eee81730382c58458cec94fa64af1db30f4bbfac3ae6ccf9cca421e9b859
    certainty: static
  - path: bawan-mcp/bawan/platform/api_client.py
    startLine: 256
    endLine: 268
    digest: sha256:5cffad7e6405864f36255e8d26cd1d5d5ad209151f0f6a409c85b33bf97b372d
    certainty: static
  - path: bawan-mcp/bawan/platform/api_client.py
    startLine: 329
    endLine: 357
    digest: sha256:744b94a75959ded80d7a0f00216a7522b46aa3a2660193da25c7f95c491bcc33
    certainty: static
  - path: bawan-mcp/bawan/platform/api_client.py
    startLine: 318
    endLine: 327
    digest: sha256:d309e3227a71f35a644de7e6439dc462f3dc14b32f199ebb8246df54b320d9fb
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

WHEN a caller fetches upstream data, THE BAWAN API CLIENT SHALL fetch and normalize a base_url-relative OpenAPI endpoint to a list of records, fetch parsed JSON from a complete URL (sending a POST with the JSON payload when json_body is given, since mops /mops/api/* only accepts JSON POSTs), fetch undecoded raw bytes (e.g. Big5 CSV downloads), return the first record whose 公司代號, Code, or 權證代號 matches a code (or None when the endpoint has no row for it), and return the trailing count records of a list endpoint (or the full list when no count is given) — serving identical requests from an in-memory cache per endpoint when cache_ttl is positive but never caching a caller-supplied stateful session, and propagating API failures rather than degrading to None or an empty list, so an outage is never reported as a confident false negative.

Derives from twsemcp.utils.api-client.fetch-bytes, twsemcp.utils.api-client.fetch-company-data, twsemcp.utils.api-client.fetch-data, twsemcp.utils.api-client.fetch-json, twsemcp.utils.api-client.fetch-latest-market-data