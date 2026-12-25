---
id: bawan.platform.http-transport
type: requirement
ears: unwanted
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Create pooled site sessions with TLS policy and bounded retries
sources:
  - path: bawan-mcp/bawan/platform/http_transport.py
    startLine: 56
    endLine: 67
    digest: sha256:7fd3855d2c72d675a86df9d597ab6c03ceacbf2c2a6855c89df8a5f112158a5c
    certainty: static
  - path: bawan-mcp/bawan/platform/http_transport.py
    startLine: 94
    endLine: 106
    digest: sha256:2eea0bbb48ab5d3df90a73cc0efc58cff960a702b6a523ca69bd6445b5872665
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

WHEN a session for a site is created, THE BAWAN HTTP TRANSPORT SHALL mount a pooled adapter carrying the site's TLS policy — full verification, or the relaxed strict-X509 adapter for NON_STRICT_X509_SITES when verification is on — plus the shared retry rules, with verify=False using a plain adapter without the certifi context; IF the upstream answers with a Retry-After longer than MAX_RETRY_AFTER (ten seconds), THEN the retry SHALL stop retrying and hand the error back to the caller rather than hold the site's lock for minutes, while shorter waits retry as usual.

Derives from twsemcp.utils.http-transport.increment, twsemcp.utils.http-transport.new-site-session