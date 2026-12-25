---
id: bawan.portfolio.service-risk
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Portfolio Risk Service
sources:
  - path: bawan-mcp/bawan/portfolio/service_risk.py
    startLine: 101
    endLine: 122
    digest: sha256:ef96c0d84dde14d2b7c989746c38147323481d2a0145d3d5662786a03587158d
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service_risk.py
    startLine: 125
    endLine: 137
    digest: sha256:5ca8395c930f263a4c23276ad876f2769a26bc03ee22179df3c1599df1444543
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service_risk.py
    startLine: 140
    endLine: 147
    digest: sha256:621c266ff3dee502774ea2387db158d82fc2c6d12ca95671862803730ba9b094
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service_risk.py
    startLine: 58
    endLine: 76
    digest: sha256:66339cd89fdb5b1e187f50e9892a9a1b58dc40d9d47d338886c4a39d135c9286
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service_risk.py
    startLine: 39
    endLine: 55
    digest: sha256:024ea8fdc035e2bda2e8011e002f8da4071120ee0bbe4ab1a7671c903ae3592f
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

WHEN the market regime is detected, THE RISK SERVICE SHALL fetch SPY price history over the configured lookback window and classify its Close series via risk.classify_regime with the default VIX, falling back to settings.risk_regime_default_fallback on any fetch failure, empty frame, or missing Close column; WHEN regime-adjusted sizing is requested, THE RISK SERVICE SHALL first validate the sizing inputs, detect the current regime from SPY history, and delegate to the pure risk.regime_adjusted_size with the detected regime; WHEN risk alerts are generated, THE RISK SERVICE SHALL convert positions plus prices to exposures, run the pure risk.generate_alerts, and RETURN a RiskAlertsResult carrying the alert list, its count, and the exposure count; WHEN positions are converted to exposures, THE RISK SERVICE SHALL value every position (a ticker missing from the price map falls back to its own average cost basis and is never dropped), convert Decimal values to floats, and bucket positions with a NULL persisted sector under 'Unknown'; WHEN a ticker's sector is resolved, THE RISK SERVICE SHALL fetch fundamentals and normalize an empty or whitespace sector to None, and on any provider failure log a warning and return None so position writes never depend on the fundamentals provider.

Derives from maverick.maverick.portfolio.service-risk.detect-market-regime, maverick.maverick.portfolio.service-risk.get-regime-adjusted-sizing, maverick.maverick.portfolio.service-risk.get-risk-alerts, maverick.maverick.portfolio.service-risk.positions-to-exposures, maverick.maverick.portfolio.service-risk.resolve-sector