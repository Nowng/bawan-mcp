---
id: bawan.platform.circuit-breaker
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Cool down a failing upstream site
sources:
  - path: bawan-mcp/bawan/platform/circuit_breaker.py
    startLine: 123
    endLine: 135
    digest: sha256:ecdf4daeebb59f73be3b40e2620bd671683eec0c6fa670be15a65142bb5d7fd7
    certainty: static
  - path: bawan-mcp/bawan/platform/circuit_breaker.py
    startLine: 64
    endLine: 72
    digest: sha256:b466f1c801830cdd67607f518898d1e75e62e15441219b7e03df2a9bd3af23a0
    certainty: static
  - path: bawan-mcp/bawan/platform/circuit_breaker.py
    startLine: 75
    endLine: 92
    digest: sha256:8fb78d3b8ec414eac74ec39c873dc8339b3c234333ffdf6db9da51252105e5b2
    certainty: static
  - path: bawan-mcp/bawan/platform/circuit_breaker.py
    startLine: 143
    endLine: 157
    digest: sha256:e482263ebb5b1ef33eebd719e479c10bf4e329ddc85bfc6a287aa50cdd7ab10c
    certainty: static
  - path: bawan-mcp/bawan/platform/circuit_breaker.py
    startLine: 137
    endLine: 141
    digest: sha256:4d8479d1ae0dff931186606d01cd1d9f48d2b18a9d3bb5cf9ed2944190deea67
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

WHEN a request is about to be sent to a site whose circuit is still open, THE BAWAN CIRCUIT BREAKER SHALL raise UpstreamUnavailable with the remaining cooldown and reason instead of sending the request, returning silently when the breaker is disabled or the site is not cooling down; WHEN a request fails, it SHALL classify the exception as a timeout, connection failure, or HTTP-status failure (returning None when the exception says nothing about the site's health) or classify the response — counting HTTP 403/429 and anti-scraping block pages and HTTP 5xx as failures, honouring Retry-After, and counting empty or HTML bodies as failures for JSON-expecting requests while leaving other 4xx uncounted — then count the failure and open the circuit when the site refused us, the failure is on a re-probe, or the consecutive-failure threshold is reached, cooling down for a doubled cooldown capped at max_cooldown (or longer when Retry-After asks); WHEN a request succeeds, it SHALL clear that site's failure state and close the circuit if it had been open, logging that the probe succeeded.

Derives from twsemcp.utils.circuit-breaker.check, twsemcp.utils.circuit-breaker.failure-of-exception, twsemcp.utils.circuit-breaker.failure-of-response, twsemcp.utils.circuit-breaker.failure, twsemcp.utils.circuit-breaker.success