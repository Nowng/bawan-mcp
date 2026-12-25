---
id: bawan.portfolio.tools
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Portfolio Tools
sources:
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 343
    endLine: 372
    digest: sha256:bd36e1fd996bebc68b403b857ab48434ef58e5f2f8ccf4c2659e9a1d37e0399f
    certainty: static
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 78
    endLine: 101
    digest: sha256:394bf93560ba32c838a7e585ba693872a44aa019a6d829fcd12e9b4bed5fb077
    certainty: static
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 238
    endLine: 257
    digest: sha256:b6068d163aedd497860480987d7974c09bdfc46e75bc053553c20486a5b8886d
    certainty: static
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 141
    endLine: 157
    digest: sha256:cc53727626dbf74a8c013a1fd48452040ee9e37bde02bda0069d41a4f0d2d20d
    certainty: static
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 178
    endLine: 193
    digest: sha256:05d87ab20c7c2704e6ecc695680e6c90cf4c1cb88c0a8299015ab576384ca8cb
    certainty: static
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 196
    endLine: 212
    digest: sha256:c290b7633cbb54c60f72b37c35b001f204b5010eda0a8ed29ae4462b3c17d5ee
    certainty: static
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 104
    endLine: 116
    digest: sha256:0d9f8687c5c2b30aaec049df0c6db81289a402c32242855d5e0f862f504284f9
    certainty: static
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 260
    endLine: 277
    digest: sha256:dbd562ab517ceb29bbd8d0fec251e1ba6b4a5058ca4c288fefac6260efa98261
    certainty: static
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 280
    endLine: 303
    digest: sha256:8f799662eead25c7fb3c465fc345f5dda60dec78eac0d52f4dfcea79edfea2d5
    certainty: static
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 215
    endLine: 235
    digest: sha256:ce68bdbd46d7fb42fa4eb1981ba57edbbd22de1eec482d39244a75145c883c39
    certainty: static
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 119
    endLine: 138
    digest: sha256:64c5a1ebbca9a8268598a93cc4276c30b39f517d2160a923da680a6e08653661
    certainty: static
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 160
    endLine: 175
    digest: sha256:7b9c876f2aa061b14c640d93df544f1a57908d7604bed82b29ec07ca7ab14e4a
    certainty: static
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 309
    endLine: 340
    digest: sha256:acec0cba82cf3d329ca6600643993f0fc39c9164ce14ade1895a03901554314f
    certainty: static
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 343
    endLine: 372
    digest: sha256:bd36e1fd996bebc68b403b857ab48434ef58e5f2f8ccf4c2659e9a1d37e0399f
    certainty: static
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 309
    endLine: 340
    digest: sha256:acec0cba82cf3d329ca6600643993f0fc39c9164ce14ade1895a03901554314f
    certainty: static
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 283
    endLine: 306
    digest: sha256:e8b672a515a5c744360215f50f4bbf1fb1063378a24f5e5be3b4aa7d7849f098
    certainty: static
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 343
    endLine: 372
    digest: sha256:bd36e1fd996bebc68b403b857ab48434ef58e5f2f8ccf4c2659e9a1d37e0399f
    certainty: static
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 416
    endLine: 425
    digest: sha256:ac22b12d5c33c3ead1d00a452dec42b2cb42d71cb47df08f595d5424123a5aea
    certainty: static
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 72
    endLine: 75
    digest: sha256:c98f8369e29cc50ab36bcd173119ada2d2be48965c73e8b3831fd83e05775dcd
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

WHEN the portfolio://my-holdings resource is read, THE PORTFOLIO TOOL LAYER SHALL return a JSON string of the default user's and default portfolio's live-priced snapshot, stamped with status=success plus uri, description, and mimeType=application/json, for AI context rather than direct user invocation; on failure it SHALL return a JSON error envelope with the same uri instead of raising; WHEN portfolio_add_position is invoked, THE PORTFOLIO TOOL LAYER SHALL convert shares and purchase price to Decimal via str() and delegate to PortfolioService.add_position (add-or-average semantics), returning a success envelope with the position payload; any exception is caught and returned as a status=error envelope rather than propagating; WHEN portfolio_check_position_risk is invoked, THE PORTFOLIO TOOL LAYER SHALL delegate to PortfolioService.check_position_risk (current versus projected portfolio risk if the shares were added at the entry price) and return the payload with status=success and portfolio_name; errors become status=error; WHEN portfolio_clear_portfolio is invoked without confirm=True, THE PORTFOLIO TOOL LAYER SHALL refuse with a status=error envelope ('Must set confirm=True to clear portfolio'); WHEN confirm is True it SHALL delete every position via PortfolioService.clear_portfolio and return the cleared count; errors become status=error; WHEN portfolio_compare_tickers is invoked, THE PORTFOLIO TOOL LAYER SHALL delegate to PortfolioService.compare_tickers for the given tickers — or the portfolio's own holdings (which requires at least 2) when tickers is omitted — returning the payload with status=success; errors become status=error; WHEN portfolio_correlation_analysis is invoked, THE PORTFOLIO TOOL LAYER SHALL delegate to PortfolioService.correlation_analysis for the given tickers — or the portfolio's holdings (requiring at least 2) when tickers is omitted — returning the correlation matrix and diversification payload with status=success; errors become status=error; WHEN portfolio_get_my_portfolio is invoked, THE PORTFOLIO TOOL LAYER SHALL return the full snapshot from PortfolioService.get_portfolio (every position plus live-priced metrics) with status=success merged into the payload; errors become a status=error envelope; WHEN portfolio_get_regime_adjusted_sizing is invoked, THE PORTFOLIO TOOL LAYER SHALL delegate to PortfolioService.get_regime_adjusted_sizing, which scales the position by the SPY-detected market regime (bull = full risk, choppy/transitional = 75%, bear = 50%), and return the payload with status=success; errors become status=error; WHEN portfolio_get_risk_alerts is invoked, THE PORTFOLIO TOOL LAYER SHALL return alert_count plus serialized alerts (sector concentration, oversized positions, drawdown breaches) with status=success, or — WHEN the portfolio holds zero positions — a status=empty envelope with an empty alerts list; errors become status=error; WHEN portfolio_get_risk_dashboard is invoked, THE PORTFOLIO TOOL LAYER SHALL return the dashboard (total value, sector concentration, parametric VaR 95/99, unrealized P&L) with status=success and portfolio_name, or — WHEN the portfolio holds zero positions — a status=empty envelope with an explanatory message; errors become status=error; WHEN portfolio_remove_position is invoked, THE PORTFOLIO TOOL LAYER SHALL remove the given share count from the ticker — converting it to Decimal only when provided — or the entire position when shares is omitted, returning the service result envelope with status=success; errors become status=error; WHEN portfolio_risk_adjusted_analysis is invoked, THE PORTFOLIO TOOL LAYER SHALL delegate to PortfolioService.risk_adjusted_analysis (ATR-based sizing/stop/target plus an existing-position block when the portfolio already holds the ticker) and return its payload with status=success; errors become status=error; WHEN portfolio_watchlist_add is invoked, THE PORTFOLIO TOOL LAYER SHALL delegate to PortfolioService.add_watchlist_item; repeat calls for the same symbol add another entry rather than replacing it, and the item payload is returned with status=success; errors become status=error; WHEN portfolio_watchlist_brief is invoked, THE PORTFOLIO TOOL LAYER SHALL delegate to PortfolioService.watchlist_brief, returning per-symbol notes, days-on-watchlist, and the current market-data price, with status=success; errors become status=error; WHEN portfolio_watchlist_create is invoked, THE PORTFOLIO TOOL LAYER SHALL delegate to PortfolioService.create_watchlist, whose name must be unique, and return the created watchlist payload with status=success; errors become status=error; WHEN portfolio_watchlist_list is invoked, THE PORTFOLIO TOOL LAYER SHALL return every watchlist's ids, names, and descriptions in creation order with status=success and the watchlist count; errors become status=error; WHEN portfolio_watchlist_remove is invoked, THE PORTFOLIO TOOL LAYER SHALL delegate to PortfolioService.remove_watchlist_item and return the removal result with status=success; errors become status=error; WHEN register is called, THE PORTFOLIO TOOL LAYER SHALL register all twenty-one portfolio tools on the FastMCP server — read-only analysis tools with read_only_hint=True; add_position, watchlist_create, watchlist_add, journal add/close with non-destructive add hints; remove_position destructive+non-idempotent; clear_portfolio destructive+idempotent; watchlist_remove destructive+idempotent (every matching row deleted per call) — and mount the portfolio://my-holdings resource; WHEN configure has not been called, THE PORTFOLIO TOOL LAYER SHALL raise RuntimeError('portfolio.tools: configure(service) was not called') instead of serving any request, otherwise return the wired service.

Derives from maverick.maverick.portfolio.tools.my-holdings-resource, maverick.maverick.portfolio.tools.portfolio-add-position, maverick.maverick.portfolio.tools.portfolio-check-position-risk, maverick.maverick.portfolio.tools.portfolio-clear-portfolio, maverick.maverick.portfolio.tools.portfolio-compare-tickers, maverick.maverick.portfolio.tools.portfolio-correlation-analysis, maverick.maverick.portfolio.tools.portfolio-get-my-portfolio, maverick.maverick.portfolio.tools.portfolio-get-regime-adjusted-sizing, maverick.maverick.portfolio.tools.portfolio-get-risk-alerts, maverick.maverick.portfolio.tools.portfolio-get-risk-dashboard, maverick.maverick.portfolio.tools.portfolio-remove-position, maverick.maverick.portfolio.tools.portfolio-risk-adjusted-analysis, maverick.maverick.portfolio.tools.portfolio-watchlist-add, maverick.maverick.portfolio.tools.portfolio-watchlist-brief, maverick.maverick.portfolio.tools.portfolio-watchlist-create, maverick.maverick.portfolio.tools.portfolio-watchlist-list, maverick.maverick.portfolio.tools.portfolio-watchlist-remove, maverick.maverick.portfolio.tools.register, maverick.maverick.portfolio.tools.require-service