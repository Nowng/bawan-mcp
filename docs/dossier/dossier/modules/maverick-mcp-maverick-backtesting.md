# Module maverick-mcp/maverick/backtesting

<a id="bawan.backtest.analysis"></a>
### bawan.backtest.analysis — Backtest Analysis

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.backtest.analysis.md
- citations:
- maverick-mcp/maverick/backtesting/analysis.py:159-206 (static) sha256:ec0b7146f337f03f22f29ea25b242ba75105e5148dfaec6aa3f3795958f24c99
- maverick-mcp/maverick/backtesting/analysis.py:313-325 (static) sha256:c67bb2baf0b235439ab44540619600687fc5ac1378a7267f207ed8779e255989
- maverick-mcp/maverick/backtesting/analysis.py:128-156 (static) sha256:30594552de588cb09f622c62e12e8cbf8540db0de9b5b6523dd43a2a57b66382
- maverick-mcp/maverick/backtesting/analysis.py:341-383 (static) sha256:daf2d79e2ff28d71454e104025d181db4c4aa1663b83e5f2837ee1e59a46c0b0
- maverick-mcp/maverick/backtesting/analysis.py:328-338 (static) sha256:ed947d82dbc505b274c759b0176219a804c0f8a3c78c8789abb5482968d3ca40
- maverick-mcp/maverick/backtesting/analysis.py:386-401 (static) sha256:1ec9b1a92bf8a4a8fe36dbddf4a3175a93fa3b5d4f54e6b95ea2a782bd17fa27
- maverick-mcp/maverick/backtesting/analysis.py:253-283 (static) sha256:3cf03f15840924945ac211b038990500e67cf675079deda8dc3522a9157e9e3b
- maverick-mcp/maverick/backtesting/analysis.py:286-310 (static) sha256:72a0321decbc3ed39f5621082071874482726141f680f620235566455a0057de
- maverick-mcp/maverick/backtesting/analysis.py:54-125 (static) sha256:b4883f548b835b0e9753812f05e90c44a99cd89ccc545e8487b9f8160b872190
- maverick-mcp/maverick/backtesting/analysis.py:209-230 (static) sha256:b00a2baecbf41280abfe44e25c7a13145eb286546b33c952a1a0a239151725ba
- maverick-mcp/maverick/backtesting/analysis.py:233-250 (static) sha256:165ed913885ae4d99583b4c83bb41468f4d665d52cb11b9b05c492a4c94d4226
- maverick-mcp/maverick/backtesting/analysis.py:404-471 (static) sha256:9314835120fff57b50a6fe4fd297d6858aea6aaddc54e1a6231810cc9d7b4a3e

WHEN trades are analyzed, THE ANALYSIS SHALL return a 'No trades' quality record for an empty trade list, and otherwise classify frequency from the total trade count and quality from win rate with profit factor or no-losses conditions (Excellent at win rate 0.60 or above with profit factor 1.5 or more or no losses, Good at 0.50 or above with 1.2 or more or no losses, Average at 0.40 or above, else Poor), RETURNING the full TradeQuality record; WHEN a BacktestResult is analyzed, THE ANALYSIS SHALL return a BacktestAnalysis combining the performance grade, risk assessment, trade quality, strengths, weaknesses, recommendations, and narrative summary of its metrics and trades; WHEN metrics are risk-assessed, THE ANALYSIS SHALL classify the risk level from the absolute maximum drawdown (Very High above 0.40, High above 0.30, Medium above 0.20, Low-Medium above 0.10, else Low) and RETURN a RiskAssessment with drawdown, Sortino, Calmar, and recovery metrics, risk-adjusted return as Sortino when positive else Sharpe, and downside protection Good, Moderate, or Poor by Sortino thresholds; WHEN backtest results are compared, THE ANALYSIS SHALL raise ValueError for an empty result list, build one graded comparison row per result, rank them by Sharpe ratio descending, and RETURN the rankings plus the best overall, best return, best Sharpe, smallest drawdown, and best win rate rows with a summary; WHEN a comparison summary is generated, THE ANALYSIS SHALL name the best-performing strategy with its Sharpe ratio and total return, and note how many other tested strategies it outperformed; WHEN a Monte Carlo summary is generated, THE ANALYSIS SHALL state the expected return, probability of profit, and 95% Value at Risk, then append a verdict clause (strong probabilistic edge at profit probability 0.8 or above with expected return above 0.10, positive expectancy at 0.6 or above with positive expected return, else may not have sufficient edge for live trading); WHEN recommendations are generated, THE ANALYSIS SHALL list improvement recommendations triggered by metric thresholds (drawdown above 0.25, win rate below 0.45, fewer than 20 or more than 200 trades, risk-reward below 1.5, profit factor below 1.2, Sharpe below 1.0, and a Kelly-sized position when 0 < Kelly < 0.25), or 'Strategy performing well, consider live testing' when none apply; WHEN a narrative summary is generated, THE ANALYSIS SHALL describe total return, Sharpe ratio, maximum drawdown, win rate, and trade count, then append a verdict clause by Sharpe and drawdown bands (excellent, good, moderate, or needs significant improvement before live trading); WHEN backtest metrics are graded, THE ANALYSIS SHALL score them on a 100-point rubric weighting Sharpe 30, total return 25, win rate 20, maximum drawdown 15, and profit factor 10, and RETURN an A-F letter grade (A at 90 or above, B at 80, C at 70, D at 60, F below); WHEN metrics are examined for strengths, THE ANALYSIS SHALL list the strength statements whose thresholds are met (Sharpe 1.5 or above, win rate 0.60 or above, drawdown 0.15 or below, no losses or profit factor 1.5 or above, Sortino 2.0 or above, Calmar 1.0 or above, recovery factor 3.0 or above, total return 0.30 or above), or 'Consistent performance' when none apply; WHEN metrics are examined for weaknesses, THE ANALYSIS SHALL list the weakness statements whose thresholds are crossed (Sharpe below 0.5, win rate below 0.40, drawdown above 0.30, profit factor below 1.0, fewer than 10 trades, negative Sortino, negative total return), or 'Room for optimization' when none apply; WHEN trades are Monte Carlo simulated, THE ANALYSIS SHALL raise ValueError for an empty trade list, bootstrap-resample the trades' returns num_simulations times using a private seeded RNG so determinism never depends on global state, compute each simulation's compounded total return and maximum drawdown, and RETURN expected return and drawdown with standard deviations and percentiles at the requested confidence levels, probability of profit, the positional first-level VaR, and a summary.

Derives from maverick.backtesting.analysis.analyze-trades, maverick.backtesting.analysis.analyze, maverick.backtesting.analysis.assess-risk, maverick.backtesting.analysis.compare-strategies, maverick.backtesting.analysis.generate-comparison-summary, maverick.backtesting.analysis.generate-mc-summary, maverick.backtesting.analysis.generate-recommendations, maverick.backtesting.analysis.generate-summary, maverick.backtesting.analysis.grade-performance, maverick.backtesting.analysis.identify-strengths, maverick.backtesting.analysis.identify-weaknesses, maverick.backtesting.analysis.monte-carlo-simulation

<a id="bawan.backtest.engine"></a>
### bawan.backtest.engine — Backtest Engine

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.backtest.engine.md
- citations:
- maverick-mcp/maverick/backtesting/engine.py:230-269 (static) sha256:410859ea5c069c9ef05347d94054aefe7fa412f4cd39a3e3d2d32da01eadfa2a
- maverick-mcp/maverick/backtesting/engine.py:272-297 (static) sha256:eaca2e8dc595d364ac39f38bc801d7ff2b6a65e1f7d6c69964f432feb47dea87
- maverick-mcp/maverick/backtesting/engine.py:134-158 (static) sha256:0a4e6c8170414f8606971b93b28766cb7865f80fc0df7d6266f5a26b94450eaf
- maverick-mcp/maverick/backtesting/engine.py:368-484 (static) sha256:3ed28fb63475eae9a9f12547d7d1ab59b2695f6cb180bc2f33f181b35ce5c8ea
- maverick-mcp/maverick/backtesting/engine.py:210-219 (static) sha256:678529dffc6fe61f929872b936c8ce82b57497dea4891af23027028abd63e19c
- maverick-mcp/maverick/backtesting/engine.py:161-180 (static) sha256:a2a945fc568c7d04887acb266e9506c0abac2153b84ae7cbcbdc5898a0d5fbbb
- maverick-mcp/maverick/backtesting/engine.py:183-207 (static) sha256:c200800e313bf69d284a12977b15ee50ebfae9a1db877377dc39310afd567247
- maverick-mcp/maverick/backtesting/engine.py:300-356 (static) sha256:17ac781074eb9dfc1a21e045a071b419e86cf292390af0209f1e8e7050bd26da
- maverick-mcp/maverick/backtesting/engine.py:94-111 (static) sha256:0541481f6ef24c4fa8404f67e04c9104b8c2d80caaae5a2c345bc82d7812fc55

WHEN a portfolio's metrics are extracted, THE ENGINE SHALL build a BacktestMetrics with total and annualized return, Sharpe, Sortino, and Calmar ratios, maximum drawdown, win rate, Decimal profit factor with status, expectancy, trade counts, average win and loss, best and worst trade, average duration in days, Kelly criterion, recovery factor, and risk-reward ratio, collapsing every scalar through the safe-float default; WHEN trades are extracted, THE ENGINE SHALL return an empty list for a portfolio with no trades, and otherwise build one TradeRecord per readable trade row via model_validate with entry and exit dates and prices, size, P&L, return, and duration, supplying return as a dict key because the field's alias is the reserved word 'return'; WHEN the Kelly criterion is computed, THE ENGINE SHALL return 0.0 when the portfolio has no trades, no valid win rate, or degenerate or non-finite win and loss averages, and otherwise RETURN win rate times average win minus one minus win rate times average loss, over average win, clamped to the -100% to 25% range; WHEN the parameter grid is optimized, THE ENGINE SHALL validate the frame and optimization metric, raise ValueError when the grid produces no combinations, evaluate signal_fn at every combination in chunks sized by the settings when the combination count exceeds the chunk threshold, skip combinations whose simulation raises, and RETURN the top-N rows ranked best-first with best parameters and metric value, combinations tested and valid counts, ranking profit-factor results so no-losses status outranks finite, which outranks other statuses; WHEN the profit factor is computed, THE ENGINE SHALL return (None, 'no_trades') with no trades, (None, 'no_losses') when only profits exist, (None, 'no_realized_pnl') when there is neither profit nor loss, and otherwise the sum of positive trade P&L over the negated sum of negative P&L with status 'finite', using Decimal arithmetic over vectorbt's trade set including open marked-to-market P&L; WHEN the recovery factor is computed, THE ENGINE SHALL return total return divided by the absolute maximum drawdown, or 0.0 when either value is missing, zero, or NaN, or when the result is not finite; WHEN the risk-reward ratio is computed, THE ENGINE SHALL return 0.0 when there are no trades or degenerate or non-finite win and loss averages, and otherwise RETURN the absolute average winning P&L divided by the absolute average losing P&L; WHEN a backtest is run over a frame with entry and exit signals, THE ENGINE SHALL validate the frame and require the signals to match the frame length, simulate a daily vectorbt portfolio using the settings' initial capital, fees, and slippage, and RETURN a full-fidelity BacktestResult with extracted metrics and trades, equity curve and drawdown series, dates taken from the frame index, and the symbol, strategy, and parameters metadata; WHEN a frame is validated for backtesting or optimization, THE ENGINE SHALL reject None or empty frames, frames with fewer than the minimum row count, and frames lacking a close or Close column, and RETURN the close price Series once the frame passes.

Derives from maverick.backtesting.engine.extract-metrics, maverick.backtesting.engine.extract-trades, maverick.backtesting.engine.kelly-criterion, maverick.backtesting.engine.optimize-parameters, maverick.backtesting.engine.profit-factor, maverick.backtesting.engine.recovery-factor, maverick.backtesting.engine.risk-reward-ratio, maverick.backtesting.engine.run-backtest, maverick.backtesting.engine.validate-frame

<a id="bawan.backtest.engine-root"></a>
### bawan.backtest.engine-root — Lazily resolve extra-only backtesting names

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.backtest.engine-root.md
- citations:
- maverick-mcp/maverick/backtesting/__init__.py:124-143 (static) sha256:3822e7fc3463e78498ef684340d42b7ff094363461ceb8d22e1f6eb6d76b7155

WHEN an attribute is accessed on the backtesting package, THE BACKTESTING PACKAGE SHALL raise AttributeError for names outside the lazy-export table, raise an ImportError naming the '[backtesting]' extra when the extra is not installed, and otherwise import the target module and RETURN the requested name, so a missing extra yields one clear ImportError instead of vectorbt's opaque import trace.

Derives from maverick.backtesting.getattr

<a id="bawan.backtest.optimization"></a>
### bawan.backtest.optimization — Generate strategy parameter grid by type and level

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.backtest.optimization.md
- citations:
- maverick-mcp/maverick/backtesting/optimization.py:28-54 (static) sha256:7868ac8790658973b34210a44c719661c1af5d1cdd0afb8934569fcb303a5ad8

WHEN a parameter grid is requested for a strategy type and optimization level, THE BACKTESTING OPTIMIZER SHALL dispatch to the corresponding grid builder and RETURN the parameter search grid for one of the five legacy-supported strategies (sma_cross, rsi, macd, bollinger, momentum), and RAISE ValueError for any other strategy type.

Derives from maverick.backtesting.optimization.generate-param-grid

<a id="bawan.backtest.service"></a>
### bawan.backtest.service — Backtest Service

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.backtest.service.md
- citations:
- maverick-mcp/maverick/backtesting/service.py:338-408 (static) sha256:03049873ad28e60518d76b036f89250c13dc31eb01331110ea6f3c7add4891ae
- maverick-mcp/maverick/backtesting/service.py:269-314 (static) sha256:9666229379f82ccb89e8409ed228eed00627836d2a85aaf45aea26841932ab20
- maverick-mcp/maverick/backtesting/service.py:109-118 (static) sha256:5d083952710ca70c1a4fe1067080fc169a17041eadddea63d90e45ab72504116
- maverick-mcp/maverick/backtesting/service.py:318-334 (static) sha256:44fcfc6ca562bce616a6e6c9986ff8aa7a33dfa699c7c9f6c50c008a60eb0418
- maverick-mcp/maverick/backtesting/service.py:234-265 (static) sha256:7f9b219f7e3b43d18e381b687eea04b199ac6fcf4e33f890dfa1b793cfa5ee8c
- maverick-mcp/maverick/backtesting/service.py:205-230 (static) sha256:eacde9aa1e17fff6f58d3f222794ca6bfab4ade0005a3eea04928b1b626205d5
- maverick-mcp/maverick/backtesting/service.py:154-201 (static) sha256:47f067806554766fcba11ea75081dfba216d968f68e5345cb6de194603b639bf
- maverick-mcp/maverick/backtesting/service.py:120-150 (static) sha256:95524e4171efe07e46a97a6b677d4f005a2ee51f93d3d7fba67b5ce3d137de85
- maverick-mcp/maverick/backtesting/service.py:95-107 (static) sha256:008f5f91bb85c82c4ce9885eff58a8ed311bc3f62cf0193a021b71a5ae936c40

WHEN a backtest_portfolio request arrives, THE BACKTESTING SERVICE SHALL run the same strategy on each symbol with bounded concurrency using initial capital split by position_size, aggregate average total return, average Sharpe, the worst (most negative) constituent max drawdown, and total trades, and RAISE a ValueError only if no symbol could be backtested; WHEN a compare_strategies request arrives, THE BACKTESTING SERVICE SHALL backtest the requested strategies (defaulting to sma_cross, rsi, macd, bollinger, momentum) over the 365-day default range with bounded concurrency, RETURN the comparison with per-strategy failures recorded, and RAISE a ValueError only when no strategy could be backtested at all; WHEN price history is needed for a symbol and date range, THE BACKTESTING SERVICE SHALL fetch it via the injected MarketDataService and lowercase-normalize the column names before any engine or strategy call; IF the fetch returns nothing or an empty frame, THEN IT SHALL raise a ValueError naming the symbol and range; WHEN a list_strategies request arrives, THE BACKTESTING SERVICE SHALL collect template info for every available strategy and RETURN a StrategyCatalog with the per-strategy infos, total count, and fixed trend_following/mean_reversion/momentum category groupings; WHEN a monte_carlo_simulation request arrives, THE BACKTESTING SERVICE SHALL first run the underlying single-symbol backtest over the resolved date range (365-day default) with the configured settings capital, then RETURN the analysis module's simulation results over the realized trades for the requested number of simulations; WHEN an optimize_strategy request arrives, THE BACKTESTING SERVICE SHALL resolve dates with a 730-day default lookback, fetch the price frame, build the parameter grid for the strategy and optimization level, and RETURN the engine's top-N optimization result for the chosen metric; WHEN a run_backtest request arrives for a symbol and strategy, THE BACKTESTING SERVICE SHALL resolve the date range with a 365-day default lookback, merge the supplied strategy parameter overrides into the strategy defaults, run the single-symbol backtest, and RETURN the result enriched with the analysis block, all under the analysis timeout; WHEN a single-symbol, single-strategy backtest is requested, THE BACKTESTING SERVICE SHALL fetch the normalized price frame, fall back to the strategy's default parameters when none are supplied, generate entry/exit signals, and run the pure engine with settings adjusted for the requested initial capital; WHEN any backtesting coroutine is executed, THE BACKTESTING SERVICE SHALL bound it by settings.analysis_timeout_seconds and, IF the timeout elapses, RAISE a ValueError with a clear timeout message instead of propagating the raw TimeoutError.

Derives from maverick.backtesting.service.backtest-portfolio, maverick.backtesting.service.compare-strategies, maverick.backtesting.service.fetch-frame, maverick.backtesting.service.list-strategies, maverick.backtesting.service.monte-carlo-simulation, maverick.backtesting.service.optimize-strategy, maverick.backtesting.service.run-backtest, maverick.backtesting.service.run-single-backtest, maverick.backtesting.service.run

<a id="bawan.backtest.service-ml"></a>
### bawan.backtest.service-ml — Backtest ML Service

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.backtest.service-ml.md
- citations:
- maverick-mcp/maverick/backtesting/service_ml.py:237-316 (static) sha256:b7b4e716305d41004a35eadf14b0a4fd519ccaa90d1e8ebb15789440f4be6f46
- maverick-mcp/maverick/backtesting/service_ml.py:320-425 (static) sha256:1f34083c09d0eb4c0a0c3caed6517fd643a08ebbd254d71231ee4c3f356a5127
- maverick-mcp/maverick/backtesting/service_ml.py:65-184 (static) sha256:eae46afb572c0bad911d80d46091e4ead8d1c832ffe0483dd39dd5d9a5caeb85
- maverick-mcp/maverick/backtesting/service_ml.py:188-233 (static) sha256:9c7f0faa653e7fdb74b459985743983b7aecaadcafdaa3725885de5d929ec17c

WHEN an analyze_market_regimes request arrives, THE BACKTESTING SERVICE SHALL fetch enough history (at least lookback_period + 50 points, 365-day default range), fit a MarketRegimeDetector, walk rolling windows to build a regime history, and RETURN regime counts, percentages, average durations, the last 20 history entries, and the switch count, using the hardcoded Bear/Sideways/Bull regime-name mapping preserved from legacy; WHEN a create_strategy_ensemble request arrives, THE BACKTESTING SERVICE SHALL build real template-strategy members (default sma_cross, rsi, macd), wrap them in a StrategyEnsemble, process at most five symbols sequentially (skipping fetch failures, insufficient history, and the symbol limit), backtest each with the engine, and RETURN aggregate return/trade metrics plus final weights and skipped-symbol reasons; an empty result raises ValueError; WHEN an ML-strategy backtest request arrives, THE BACKTESTING SERVICE SHALL fetch at least 200 data points over the 730-day default range, split them train/test by train_ratio (requiring 100 training and 50 test rows), build the requested strategy (ml_predictor, adaptive/online_learning, ensemble, or regime_aware), generate signals on the test data, run the engine, and RETURN an MLBacktestResult with training metadata plus any feature-importance, regime, or weight analyses the strategy exposes; unsupported strategy types or insufficient data raise ValueError; WHEN a train_ml_predictor request arrives, THE BACKTESTING SERVICE SHALL fetch at least 200 data points over the 730-day default range, train an MLPredictor of the requested model type with the given target periods and return threshold, and RETURN an MLTrainingResult describing the period, data size, model parameters, and training metrics.

Derives from maverick.backtesting.service-ml.analyze-market-regimes, maverick.backtesting.service-ml.create-strategy-ensemble, maverick.backtesting.service-ml.run-ml-strategy-backtest, maverick.backtesting.service-ml.train-ml-predictor

<a id="bawan.backtest.service-support"></a>
### bawan.backtest.service-support — Backtest Service Support

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.backtest.service-support.md
- citations:
- maverick-mcp/maverick/backtesting/service_support.py:160-183 (static) sha256:5bf918f7b407a9230504584b333578e33d05a512cea10b5a5cceb6790ecc4c02
- maverick-mcp/maverick/backtesting/service_support.py:191-207 (static) sha256:9874da7affa5044c7e94d10744038d0c4526ca3a42486edaa0ae5b3de3b36495
- maverick-mcp/maverick/backtesting/service_support.py:60-72 (static) sha256:f1f9c44920ec2e86f7e405c030508e539626d6e07a5d1637155535776baf0f7a
- maverick-mcp/maverick/backtesting/service_support.py:119-131 (static) sha256:85e61848682989128f81c6b3aabe2537c4c31d3261b6c59c43d78f141add799a
- maverick-mcp/maverick/backtesting/service_support.py:106-116 (static) sha256:123607d6d41882a93ed06e4f1c1b744e6d4a0a2de18f8b65383cd4f59c84ba61

WHEN a batch of per-item backtests runs, THE BACKTESTING SERVICE SHALL execute them under a shared semaphore limited to BATCH_CONCURRENCY (6, matching legacy parallelism) and RETURN successes and failures as separate lists in input order, so one item's error never cancels the others; WHEN a walk-forward summary is requested, THE BACKTESTING SERVICE SHALL compose text stating average return, Sharpe ratio, and profitable-period consistency, and append a robustness verdict: robust when Sharpe >= 1.0 and consistency >= 0.7, moderate when Sharpe >= 0.5 and consistency >= 0.5, otherwise a warning that the strategy may not be robust; WHEN a TemplateStrategy is built for an ensemble base, THE BACKTESTING SERVICE SHALL require the strategy type to exist in STRATEGY_TEMPLATES and default its parameters to the template's own defaults; IF the type is unknown, THEN IT SHALL raise a ValueError naming the offending strategy and listing the available ones; WHEN parameters are resolved for a strategy, THE BACKTESTING SERVICE SHALL start from that strategy template's default parameters (or an empty base for an unknown strategy) and override every key whose supplied value is not None, reproducing legacy's two-branch parameter resolution; WHEN a backtesting tool call omits dates, THE BACKTESTING SERVICE SHALL default the end date to today and the start date to end minus the tool's own default_days lookback, honoring any supplied ISO start/end dates as-is.

Derives from maverick.backtesting.service-support.gather-bounded, maverick.backtesting.service-support.generate-wf-summary, maverick.backtesting.service-support.init-2, maverick.backtesting.service-support.merge-parameters, maverick.backtesting.service-support.resolve-dates

<a id="bawan.backtest.tools"></a>
### bawan.backtest.tools — Backtest Tools

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.backtest.tools.md
- citations:
- maverick-mcp/maverick/backtesting/tools.py:213-246 (static) sha256:00718db1407191b15db1e76208abee212e5de7ec5b579cf099e25d42a8b4ca0a
- maverick-mcp/maverick/backtesting/tools.py:186-200 (static) sha256:58c74f30f64dc8bbeda75e451838f30c2f41f27f2df52ac2cf5f9659b02a5c59
- maverick-mcp/maverick/backtesting/tools.py:203-210 (static) sha256:35d490e6879dc6fba4dc8453f080ec7b823aa88c328787001a6366df718881e8
- maverick-mcp/maverick/backtesting/tools.py:158-183 (static) sha256:87c4d866a3cadfdc98f7b88bcbd7cf0448c6e07b36056c82bb909f5149a1ba88
- maverick-mcp/maverick/backtesting/tools.py:108-131 (static) sha256:ef18c67575ac50c1827241de712f4d6a81c1a733c2c2482bcb8a6990fc95be29
- maverick-mcp/maverick/backtesting/tools.py:249-271 (static) sha256:cf36247fbe2e746f16111e40664f98eef8603cdb61d604f4061a592ba1fc7872
- maverick-mcp/maverick/backtesting/tools.py:64-105 (static) sha256:3141155f9292bd1e490d7b42aeda46b4e1c2c213e53f361b0df1057ba9fc9de0
- maverick-mcp/maverick/backtesting/tools.py:134-155 (static) sha256:161c408bb8d3b929ae9b34b11345855f3484302fa552d1836ad13078a537d220
- maverick-mcp/maverick/backtesting/tools.py:290-302 (static) sha256:8232b269efc32a097057edaa28c0151a337f91e7d55002eb806f9d9b7c3773d3

WHEN a caller backtests a portfolio, THE BACKTESTING MCP SERVER SHALL backtest one strategy independently across each requested symbol and RETURN aggregated portfolio-level metrics, where total_return and average_sharpe are per-symbol averages and max_drawdown is the worst constituent drawdown rather than a joint-portfolio calculation; WHEN a caller requests a strategy comparison for a symbol, THE BACKTESTING MCP SERVER SHALL backtest the given (or default) set of strategies over the same history through the service and RETURN their ranking or an error status; WHEN a caller lists available strategies, THE BACKTESTING MCP SERVER SHALL RETURN every available rule-based strategy template with its default parameters, or an error status; WHEN a caller requests a Monte Carlo simulation for a symbol and strategy, THE BACKTESTING MCP SERVER SHALL bootstrap-resample the backtest's trades (default 1000 simulations) through the service and RETURN the estimated return/drawdown distribution or an error status; WHEN a caller requests parameter optimization for a supported strategy (sma_cross, rsi, macd, bollinger, or momentum), THE BACKTESTING MCP SERVER SHALL grid-search the strategy's parameters through the service at the chosen optimization metric and level, ranked down to the top N, and RETURN the result or an error status; WHEN a caller submits a natural-language strategy description, THE BACKTESTING MCP SERVER SHALL parse it into a strategy type and parameters using the configured BYOK LLM when available and degrading to zero-dependency keyword parsing otherwise, then RETURN the validated strategy config with the parsing method, or a defaults message when parsing is incomplete; WHEN a caller requests a single-strategy backtest for a symbol with date range, initial capital, and strategy parameters, THE BACKTESTING MCP SERVER SHALL run the backtest through the backtesting service and RETURN the metrics, trades, and analysis as a success payload, or an error status carrying the exception message when the run fails; WHEN a caller requests walk-forward analysis for a symbol and strategy, THE BACKTESTING MCP SERVER SHALL roll the strategy forward through repeated optimize/test windows (default 252-bar window, 63-bar step) via the service and RETURN the robustness results or an error status; WHEN the backtesting domain registers against an MCP server, THE BACKTESTING MODULE SHALL register all 12 backtesting tools with read-only annotations when the [backtesting] extra (vectorbt) is installed, or register zero tools with a single warning log when it is missing, and never raise either way.

Derives from maverick.backtesting.tools.backtesting-backtest-portfolio, maverick.backtesting.tools.backtesting-compare-strategies, maverick.backtesting.tools.backtesting-list-strategies, maverick.backtesting.tools.backtesting-monte-carlo-simulation, maverick.backtesting.tools.backtesting-optimize-strategy, maverick.backtesting.tools.backtesting-parse-strategy, maverick.backtesting.tools.backtesting-run-backtest, maverick.backtesting.tools.backtesting-walk-forward-analysis, maverick.backtesting.tools.register

<a id="bawan.backtest.tools-ml"></a>
### bawan.backtest.tools-ml — Backtest ML Tools

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.backtest.tools-ml.md
- citations:
- maverick-mcp/maverick/backtesting/tools_ml.py:78-110 (static) sha256:ddb4598a2a3b577dc5f3d7fd58cc1efff0a59b4a2adc944ca0ddef8538f01b31
- maverick-mcp/maverick/backtesting/tools_ml.py:113-134 (static) sha256:a2697ab3f6572f887db730df616fd7f27698612ab70b2e69bce12bbd1b2cf923
- maverick-mcp/maverick/backtesting/tools_ml.py:13-45 (static) sha256:adfb053e7446b4ad0c31a4a55706e36a6179c2ae67a480a8b37f7a6311847d43
- maverick-mcp/maverick/backtesting/tools_ml.py:48-75 (static) sha256:4445f260fcd700af92aee890c2d36a3807be5a3211b169b0d4338231029f722e

WHEN a caller requests market-regime analysis for a symbol, THE BACKTESTING MCP SERVER SHALL classify bear/sideways/bull regimes through the service using the requested method — hmm (actually a GaussianMixture fit, name kept for backward compatibility), kmeans, or threshold — silently falling back to threshold when history is too short to fit a statistical model, and RETURN per-bar regime assignments whose probabilities are the fitted model's real posterior when one exists, otherwise an honest one-hot, never a fabricated uniform distribution; WHEN a caller requests a strategy ensemble over multiple symbols, THE BACKTESTING MCP SERVER SHALL create and backtest a weighted ensemble of the base strategies through the service using the chosen weighting method, and RETURN the ensemble backtest or an error status; WHEN a caller requests an ML-strategy backtest for a symbol with a model type (ml_predictor, adaptive, ensemble, or regime_aware), train/test ratio, and model parameters, THE BACKTESTING MCP SERVER SHALL run the backtest through the backtesting service and RETURN the result or an error status; WHEN a caller requests ML predictor training for a symbol, THE BACKTESTING MCP SERVER SHALL train the chosen model (default random forest) over the price history through the service, targeting multi-period returns above a threshold, and RETURN the trained model metrics or an error status.

Derives from maverick.backtesting.tools-ml.backtesting-analyze-market-regimes, maverick.backtesting.tools-ml.backtesting-create-strategy-ensemble, maverick.backtesting.tools-ml.backtesting-run-ml-strategy-backtest, maverick.backtesting.tools-ml.backtesting-train-ml-predictor

<a id="bawan.backtest.tools-support"></a>
### bawan.backtest.tools-support — Build the bounded success response payload

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.backtest.tools-support.md
- citations:
- maverick-mcp/maverick/backtesting/tools_support.py:91-96 (static) sha256:a117f7a9d69fba0d07f57af32bc0eca29e4c12cfc1edc599826453bafb2c860e

WHEN a service-backed backtesting tool call succeeds, THE BACKTESTING TOOL LAYER SHALL dump the result to JSON, downsample every nested equity/drawdown series and cap trades with counts, add status "success", and RETURN that payload so MCP responses stay bounded.

Derives from maverick.backtesting.tools-support.success-payload

<a id="bawan.backtest.walk-forward"></a>
### bawan.backtest.walk-forward — Run walk-forward analysis on one symbol

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.backtest.walk-forward.md
- citations:
- maverick-mcp/maverick/backtesting/service_walk_forward.py:39-126 (static) sha256:66cefad2de676ca34228f3ae843c7b01105c92cb30660a9cef37923b39341bb7

WHEN a walk_forward_analysis request arrives, THE BACKTESTING SERVICE SHALL roll 504-day optimization windows followed by test windows of window_size days (default 252) stepped by step_size days (default 63) over a 1095-day default range, optimize parameters on each window via the coarse grid, backtest out-of-sample with the best parameters, and RETURN a WalkForwardResult with per-period in/out-sample metrics, average return/Sharpe/drawdown, consistency, and a robustness summary; a window with no valid optimization candidates raises ValueError.

Derives from maverick.backtesting.service-walk-forward.walk-forward-analysis
