---
id: bawan.portfolio.service
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Portfolio Service
sources:
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 85
    endLine: 544
    digest: sha256:945bb383b34617f5201fc8fa92ea49cd9a301a46a108372045708d1cb6b3f4f7
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 85
    endLine: 544
    digest: sha256:945bb383b34617f5201fc8fa92ea49cd9a301a46a108372045708d1cb6b3f4f7
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 85
    endLine: 544
    digest: sha256:945bb383b34617f5201fc8fa92ea49cd9a301a46a108372045708d1cb6b3f4f7
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 85
    endLine: 544
    digest: sha256:945bb383b34617f5201fc8fa92ea49cd9a301a46a108372045708d1cb6b3f4f7
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 85
    endLine: 544
    digest: sha256:945bb383b34617f5201fc8fa92ea49cd9a301a46a108372045708d1cb6b3f4f7
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 85
    endLine: 544
    digest: sha256:945bb383b34617f5201fc8fa92ea49cd9a301a46a108372045708d1cb6b3f4f7
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 85
    endLine: 544
    digest: sha256:945bb383b34617f5201fc8fa92ea49cd9a301a46a108372045708d1cb6b3f4f7
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 85
    endLine: 544
    digest: sha256:945bb383b34617f5201fc8fa92ea49cd9a301a46a108372045708d1cb6b3f4f7
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 85
    endLine: 544
    digest: sha256:945bb383b34617f5201fc8fa92ea49cd9a301a46a108372045708d1cb6b3f4f7
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 85
    endLine: 544
    digest: sha256:945bb383b34617f5201fc8fa92ea49cd9a301a46a108372045708d1cb6b3f4f7
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 85
    endLine: 544
    digest: sha256:945bb383b34617f5201fc8fa92ea49cd9a301a46a108372045708d1cb6b3f4f7
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 85
    endLine: 544
    digest: sha256:945bb383b34617f5201fc8fa92ea49cd9a301a46a108372045708d1cb6b3f4f7
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 85
    endLine: 544
    digest: sha256:945bb383b34617f5201fc8fa92ea49cd9a301a46a108372045708d1cb6b3f4f7
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 85
    endLine: 544
    digest: sha256:945bb383b34617f5201fc8fa92ea49cd9a301a46a108372045708d1cb6b3f4f7
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 85
    endLine: 544
    digest: sha256:945bb383b34617f5201fc8fa92ea49cd9a301a46a108372045708d1cb6b3f4f7
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 85
    endLine: 544
    digest: sha256:945bb383b34617f5201fc8fa92ea49cd9a301a46a108372045708d1cb6b3f4f7
    certainty: static
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 85
    endLine: 544
    digest: sha256:945bb383b34617f5201fc8fa92ea49cd9a301a46a108372045708d1cb6b3f4f7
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

WHEN shares are added to a portfolio, THE PORTFOLIO SERVICE SHALL validate ticker/shares/price, default the purchase date to today, resolve the sector via market data when unknown, and inside an IMMEDIATE transaction lock the portfolio, re-read holdings, merge via the ledger's add_shares, and upsert the updated position; IF the caller omits tickers for a portfolio analysis, THE PORTFOLIO SERVICE SHALL auto-fill them from the portfolio's holdings, and raise a ValueError when fewer than 2 positions exist; WHEN a prospective purchase is risk-checked, THE PORTFOLIO SERVICE SHALL reuse the existing holding's sector or resolve it via market data, fetch live prices, and delegate to service_risk.check_position_risk with the resolved sector; WHEN a portfolio is cleared, THE PORTFOLIO SERVICE SHALL lock the portfolio row in an IMMEDIATE transaction and delete every position row, returning the number of positions removed; WHEN a ticker comparison is requested, THE PORTFOLIO SERVICE SHALL resolve the tickers (auto-filling from the portfolio when omitted), delegate to analysis.compare_tickers, and attach portfolio_context to the result when auto-fill was used; WHEN a correlation analysis is requested, THE PORTFOLIO SERVICE SHALL resolve the tickers (auto-filling from the portfolio when omitted), delegate the market-data work to analysis.correlation_analysis, and stamp a portfolio_context field onto the result when auto-fill was used; WHEN the portfolio holds the analyzed ticker, THE PORTFOLIO SERVICE SHALL compute value, unrealized P&L, and percent via the ledger's Decimal position_value at the current price, recommend averaging down below cost basis or taking partial profits above 20 percent gain (otherwise hold), and return None when the ticker is not held; WHEN quotes are fetched for a list of tickers, THE PORTFOLIO SERVICE SHALL fetch them concurrently under a semaphore capped at 4, and a failed quote is logged and simply absent from the result map rather than failing the whole fetch; WHEN a portfolio snapshot is requested, THE PORTFOLIO SERVICE SHALL read stored positions, fetch live prices, compute priced positions plus aggregate metrics and sector exposure via the ledger's portfolio_snapshot_values, and stamp an as_of UTC timestamp on the PortfolioSnapshot; WHEN regime-adjusted sizing is requested, THE PORTFOLIO SERVICE SHALL delegate entirely to service_risk.get_regime_adjusted_sizing with the market-data service and portfolio settings; WHEN risk alerts are requested, THE PORTFOLIO SERVICE SHALL read stored positions, fetch live prices, and delegate to service_risk.get_risk_alerts with the portfolio settings; WHEN the risk dashboard is requested, THE PORTFOLIO SERVICE SHALL read stored positions, fetch live prices, and delegate to service_risk.get_risk_dashboard with the portfolio settings; IF a ticker is empty, contains non-alphanumeric characters, or exceeds 10 characters after trimming and uppercasing, THEN THE PORTFOLIO SERVICE SHALL raise a ValueError; otherwise it returns the uppercased ticker; WHEN shares are removed from a portfolio, THE PORTFOLIO SERVICE SHALL raise a ValueError when the ticker is not held, otherwise lock the portfolio in an IMMEDIATE transaction, apply ledger_remove_shares, delete the row when the position fully closes, or upsert the remainder; WHEN a risk-adjusted analysis is requested, THE PORTFOLIO SERVICE SHALL normalize the ticker, delegate the market-data and indicator work to analysis.risk_adjusted_analysis, and attach the existing-position P&L block when the portfolio already holds the ticker; IF a price is not positive or exceeds the configured max_price, THEN THE PORTFOLIO SERVICE SHALL raise a ValueError describing the violation; IF shares are not positive or exceed the configured max_shares, THEN THE PORTFOLIO SERVICE SHALL raise a ValueError describing the violation.

Derives from maverick.maverick.portfolio.service.add-position, maverick.maverick.portfolio.service.autofill-tickers, maverick.maverick.portfolio.service.check-position-risk, maverick.maverick.portfolio.service.clear-portfolio, maverick.maverick.portfolio.service.compare-tickers, maverick.maverick.portfolio.service.correlation-analysis, maverick.maverick.portfolio.service.existing-position-block, maverick.maverick.portfolio.service.fetch-quote-prices, maverick.maverick.portfolio.service.get-portfolio, maverick.maverick.portfolio.service.get-regime-adjusted-sizing, maverick.maverick.portfolio.service.get-risk-alerts, maverick.maverick.portfolio.service.get-risk-dashboard, maverick.maverick.portfolio.service.normalize-ticker, maverick.maverick.portfolio.service.remove-position, maverick.maverick.portfolio.service.risk-adjusted-analysis, maverick.maverick.portfolio.service.validate-price, maverick.maverick.portfolio.service.validate-shares