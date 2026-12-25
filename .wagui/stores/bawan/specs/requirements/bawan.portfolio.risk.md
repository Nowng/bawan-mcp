---
id: bawan.portfolio.risk
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Risk Management
sources:
  - path: bawan-mcp/bawan/portfolio/risk.py
    startLine: 137
    endLine: 204
    digest: sha256:074cba2e1cef8f1d3a7712f9e3814eb28a4af419943eb1913121f90e810b824e
    certainty: static
  - path: bawan-mcp/bawan/portfolio/risk.py
    startLine: 399
    endLine: 447
    digest: sha256:4f741b2b2f4666c5d46058e42eda225005937171adbcc736057ebbd888e2a342
    certainty: static
  - path: bawan-mcp/bawan/portfolio/risk.py
    startLine: 84
    endLine: 129
    digest: sha256:919f99268112b921cd4a375b8a9e13f0e2065e829a4a92eac605a9aa04df49f4
    certainty: static
  - path: bawan-mcp/bawan/portfolio/risk.py
    startLine: 264
    endLine: 335
    digest: sha256:1da5d1a047cd04dfc446957c23373f479808d82ec44e9c07613ae484092bc41f
    certainty: static
  - path: bawan-mcp/bawan/portfolio/risk.py
    startLine: 230
    endLine: 256
    digest: sha256:89bcde668ddd260d11145f47bd28f4c8047dbccfc970825fa3fc668288953601
    certainty: static
  - path: bawan-mcp/bawan/portfolio/risk.py
    startLine: 212
    endLine: 227
    digest: sha256:f6be0c4eb290bc1bc31049026e1fc4060990515ad158d7c5f1781f0d0c07a62c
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

WHEN a prospective purchase is risk-checked, THE RISK ENGINE SHALL reject non-finite or non-positive share counts and prices, merge the new shares into an existing holding at weighted-average cost (or append a new exposure with sector 'Unknown' when unheld), and RETURN the current versus projected dashboards plus the new position's value and share of the projected portfolio; WHEN a market regime is classified from a price series, VIX level, and optional breadth ratio, THE RISK ENGINE SHALL combine the four factor scores with weights 0.35 trend, 0.25 volatility, 0.25 momentum, and 0.15 breadth, and RETURN the regime (transitional below 0.45 confidence, choppy when trend and volatility are weak, otherwise bull or bear) with confidence, per-factor drivers, and votes; WHEN the dashboard is computed from position exposures, THE RISK ENGINE SHALL report total value, sector concentration fractions (including an 'Unknown' sector bucket), max sector percentage, parametric 95% and 99% VaR using configured z-scores, total P&L versus cost basis, and position count; an empty portfolio yields an all-zero dashboard; WHEN alerts are generated, THE RISK ENGINE SHALL emit critical or warning concentration alerts for sectors over the configured thresholds (skipping the 'Unknown' bucket), warning sizing alerts for positions over the position-size threshold, and a warning drawdown alert when the portfolio is down from cost basis beyond the loss threshold; alerts are computed on demand and never persisted; WHEN regime-adjusted sizing is requested, THE RISK ENGINE SHALL validate the inputs, scale the risk percent by the regime's configured multiplier (unknown regimes default to 1.0), and RETURN the share count (floored to an integer from risk amount divided by per-share risk), position value, risk amount, and adjusted risk percent; IF account size, entry price, or stop loss is not finite and greater than zero, or risk percent is not finite and nonnegative, THEN THE RISK ENGINE SHALL raise a ValueError before any market-data I/O or sizing calculation.

Derives from maverick.maverick.portfolio.risk.check-position-risk, maverick.maverick.portfolio.risk.classify-regime, maverick.maverick.portfolio.risk.compute-dashboard, maverick.maverick.portfolio.risk.generate-alerts, maverick.maverick.portfolio.risk.regime-adjusted-size, maverick.maverick.portfolio.risk.validate-regime-sizing-inputs