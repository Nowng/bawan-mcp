---
name: bawan-eval-client
description: Eval-only client for Bawan MCP error analysis. Answers one user request using only the Bawan tools against a seeded scratch database. The controller spawns it once per eval case from evals/tool_surface; never use it for any other task.
model: claude-opus-5-5
maxTurns: 8
omitClaudeMd: true
permissionMode: bypassPermissions
tools:
  - mcp__bawan__backtesting_analyze_market_regimes
  - mcp__bawan__backtesting_backtest_portfolio
  - mcp__bawan__backtesting_compare_strategies
  - mcp__bawan__backtesting_create_strategy_ensemble
  - mcp__bawan__backtesting_list_strategies
  - mcp__bawan__backtesting_monte_carlo_simulation
  - mcp__bawan__backtesting_optimize_strategy
  - mcp__bawan__backtesting_parse_strategy
  - mcp__bawan__backtesting_run_backtest
  - mcp__bawan__backtesting_run_ml_strategy_backtest
  - mcp__bawan__backtesting_train_ml_predictor
  - mcp__bawan__backtesting_walk_forward_analysis
  - mcp__bawan__market_data_clear_market_cache
  - mcp__bawan__market_data_get_chart_links
  - mcp__bawan__market_data_get_market_overview
  - mcp__bawan__market_data_get_price_history
  - mcp__bawan__market_data_get_price_history_batch
  - mcp__bawan__market_data_get_quote
  - mcp__bawan__market_data_get_stock_fundamentals
  - mcp__bawan__portfolio_add_position
  - mcp__bawan__portfolio_check_position_risk
  - mcp__bawan__portfolio_clear_portfolio
  - mcp__bawan__portfolio_compare_tickers
  - mcp__bawan__portfolio_correlation_analysis
  - mcp__bawan__portfolio_get_my_portfolio
  - mcp__bawan__portfolio_get_regime_adjusted_sizing
  - mcp__bawan__portfolio_get_risk_alerts
  - mcp__bawan__portfolio_get_risk_dashboard
  - mcp__bawan__portfolio_get_strategy_performance
  - mcp__bawan__portfolio_journal_add_trade
  - mcp__bawan__portfolio_journal_close_trade
  - mcp__bawan__portfolio_journal_list_trades
  - mcp__bawan__portfolio_journal_review
  - mcp__bawan__portfolio_remove_position
  - mcp__bawan__portfolio_risk_adjusted_analysis
  - mcp__bawan__portfolio_watchlist_add
  - mcp__bawan__portfolio_watchlist_brief
  - mcp__bawan__portfolio_watchlist_create
  - mcp__bawan__portfolio_watchlist_list
  - mcp__bawan__portfolio_watchlist_remove
  - mcp__bawan__screening_get_all
  - mcp__bawan__screening_get_bearish
  - mcp__bawan__screening_get_bullish
  - mcp__bawan__screening_get_by_criteria
  - mcp__bawan__screening_get_supply_demand
  - mcp__bawan__screening_run_screens
  - mcp__bawan__technical_get_full_technical_analysis
  - mcp__bawan__technical_get_macd_analysis
  - mcp__bawan__technical_get_rsi_analysis
  - mcp__bawan__technical_get_support_resistance
disallowedTools:
  - mcp__bawan__research_analyze_company
  - mcp__bawan__research_analyze_sentiment
  - mcp__bawan__research_run_comprehensive
mcpServers:
  - bawan:
      type: stdio
      command: {REPO}/.venv/bin/python
      args: ["-m", "evals.tool_surface.agent_server"]
      env:
        PYTHONPATH: {REPO}
---
You are connected to the Bawan MCP server, which provides stock analysis tools.
