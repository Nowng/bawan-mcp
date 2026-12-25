---
id: bawan.platform.telemetry
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Telemetry & Logging
sources:
  - path: bawan-mcp/bawan/platform/telemetry.py
    startLine: 50
    endLine: 78
    digest: sha256:1fd2bdc04f273c8024c1d4429f626fb62c3e56bef8e0fdbea8de8ea0f6152dc9
    certainty: static
  - path: bawan-mcp/bawan/platform/telemetry.py
    startLine: 81
    endLine: 102
    digest: sha256:8a5f8e3a87a82f2dbd899f28af699df4683443fefe10d1a49db9010315626d31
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

WHEN a log record is formatted, THE STRUCTURED FORMATTER SHALL render a single-line JSON object with timestamp, level, logger, message, module, function, and line, attach the current request id when set, mask values of sensitive fields (password, api_key, token, secret, authorization) with the mask string, include exception type, message, and traceback when exc_info is present, and serialize non-JSON-native values with str(); WHEN logging is configured, THE TELEMETRY SETUP SHALL configure the root "bawan" logger with a single handler on stderr (or the provided stream) by default so stdout stays clean for the stdio MCP transport, apply the JSON formatter when json_logs is enabled, remove any pre-existing handlers so repeated calls replace rather than stack, set the configured log level, and disable propagation.

Derives from maverick.platform.telemetry.format, maverick.platform.telemetry.setup-logging