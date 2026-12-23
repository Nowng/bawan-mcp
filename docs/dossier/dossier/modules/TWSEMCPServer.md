# Module TWSEMCPServer

<a id="bawan.platform.server-health"></a>
### bawan.platform.server-health — Serve a dependency-free health endpoint

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.platform.server-health.md
- citations:
- TWSEMCPServer/server.py:58-59 (static) sha256:7081424f7e61f41956cb791495b898e42fdfcb9f2f8f2a809370307070d295c7

WHEN an HTTP GET request reaches the /health endpoint, THE BAWAN SERVER SHALL respond with plain text "ok" without calling any upstream data source, so container health checks stay green even when an upstream source is down.

Derives from twsemcp.server.health
