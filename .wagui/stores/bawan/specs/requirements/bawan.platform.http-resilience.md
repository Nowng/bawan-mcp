---
id: bawan.platform.http-resilience
type: requirement
ears: state
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Rate-limit, retry, and circuit-break outbound calls
sources:
  - path: bawan-mcp/bawan/platform/http.py
    startLine: 169
    endLine: 183
    digest: sha256:b513a93be6cfaddb03f87d4f34b89eae22a02cb19116acfa8075790694af198f
    certainty: static
  - path: bawan-mcp/bawan/platform/http.py
    startLine: 107
    endLine: 139
    digest: sha256:3ce260868d7712582b706576f733af76be038c91aca7b48fcce4c90af640a5c0
    certainty: static
  - path: bawan-mcp/bawan/platform/http.py
    startLine: 235
    endLine: 271
    digest: sha256:c884679629a0710f8f724173933a3efbe5c1d69c317f1549648505723e45253a
    certainty: static
  - path: bawan-mcp/bawan/platform/http.py
    startLine: 186
    endLine: 222
    digest: sha256:c2aca44b803bdef62848685f9656dfcab5a31a7abaa35f1c07e298ce2bd6b03d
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
  - at: 2026-12-15
    by: orchestrator
    action: note
    note: "P4e-B landed 2026-12-15 (commits 76216e8, 6af906a, 92e27b6):
      bawan/platform/http_async.py + recovery ported verbatim from maverick
      platform/http.py (R1: async variant created because bawan's sync http.py
      lacks create_client); httpx>=0.28.1 moved dev→main deps. SearXNG provider
      (verbatim, R3) rides on this layer. Task report bawan/p4e-report-B.md.
      Citations still cite maverick reference sources (unchanged, verified
      historically)."
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-15
    by: orchestrator
    action: note
    note: "P4e-B landed 2026-12-15 (commits 76216e8, 6af906a, 92e27b6):
      bawan/platform/http_async.py + recovery ported verbatim from maverick
      platform/http.py (R1: async variant created because bawan's sync http.py
      lacks create_client); httpx>=0.28.1 moved dev→main deps. SearXNG provider
      (verbatim, R3) rides on this layer. Task report bawan/p4e-report-B.md.
      Citations still cite maverick reference sources (unchanged, verified
      historically)."
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN an outbound call is made, THE BAWAN RESILIENCE LAYER SHALL resolve settings (parameter or platform-wide), wait for the shared per-name token-bucket rate limiter — which refills tokens by elapsed time, consumes one when available, and otherwise sleeps exactly the deficit's worth of time and re-checks — then run a retry helper inside the per-name circuit breaker: the retry helper retries on retryable statuses (default 429, 500, 502, 503, 504) and transport errors with exponential backoff (backoff_base * 2**attempt), returning the last retryable response when retries are exhausted but re-raising transport errors; while the breaker state machine governs the admitted call, it fails fast with CircuitOpenError while open and inside the recovery window, admits exactly one probe once the window elapses, counts consecutive failures and opens at the configured threshold, closes on probe success, reopens with a fresh window on probe failure or probe cancellation, and ignores results whose generation predates a newer open or reset, so a persistently failing dependency stops taking traffic with CircuitOpenError while exhausted retryable statuses raise inside the breaker and other statuses pass through to provider handling.

Derives from maverick.platform.http.acquire, maverick.platform.http.call, maverick.platform.http.request-resilient, maverick.platform.http.request-with-retry