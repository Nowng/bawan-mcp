# Module maverick-mcp/maverick/portfolio

<a id="bawan.portfolio.analysis"></a>
### bawan.portfolio.analysis — Portfolio Analysis

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.portfolio.analysis.md
- citations:
- maverick-mcp/maverick/portfolio/analysis.py:281-326 (static) sha256:ed27f6190d1606b074184830dc0a6c9176326f083ba3fcfee1449cdc6bd81bb6
- maverick-mcp/maverick/portfolio/analysis.py:120-210 (static) sha256:0c19f6a997751deaa90badc02b7827e620647e5587eb0c498032751604217e08
- maverick-mcp/maverick/portfolio/analysis.py:329-431 (static) sha256:3864459a0e3b51b9ecba9dc2a476093444530405a048b2d4d20b1f613d8cb672

WHEN a side-by-side comparison is requested, THE ANALYSIS LAYER SHALL resolve days (defaulting to the compare default), fetch padded history, raise ValueError naming any ticker without price data, compute each ticker's comparison block, rank tickers by price change percent and by trend strength, and return the best performer, strongest trend, per-ticker rankings, and an as-of timestamp, with portfolio_context left None for the caller to stamp; WHEN a correlation analysis is requested for normalized tickers, THE ANALYSIS LAYER SHALL resolve days (defaulting to the correlation default), fetch calendar-padded history, and raise ValueError when fewer than 2 tickers have valid Close data, fewer than the configured minimum return rows remain, or any correlation is non-finite. It SHALL then return the correlation matrix, pairs above 0.7 as high-correlation and below -0.3 as potential hedges, the average off-diagonal correlation, a diversification score of (1 - avg) * 100, and a recommendation keyed at 0.3 and 0.5 thresholds, with portfolio_context left None for the caller to stamp; WHEN an ATR-based risk analysis is requested, THE ANALYSIS LAYER SHALL fetch a history_pad_calendar_days lookback and raise ValueError on fetch failure, missing High/Low/Close columns, NaN ATR, non-finite or out-of-range risk_level, non-positive price/ATR/account size, or a non-positive computed stop. It SHALL then size the position with risk_budget = account_size * 1% * (risk_level/100), stop distance = ATR * (2 - risk_factor), shares = min(account_size/price, risk_budget/distance), target = price + 3*ATR*risk_factor, and return position sizing, stop loss, scale-in entry levels at price, price - 0.5*ATR, and price - ATR, targets with a risk-reward ratio, and strategy/horizon classifications by risk level, with existing_position left None for the caller to stamp.

Derives from maverick.portfolio.analysis.compare-tickers, maverick.portfolio.analysis.correlation-analysis, maverick.portfolio.analysis.risk-adjusted-analysis

<a id="bawan.portfolio.config"></a>
### bawan.portfolio.config — Return cached portfolio settings singleton

- type: requirement
- ears: ubiquitous
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.portfolio.config.md
- citations:
- maverick-mcp/maverick/portfolio/config.py:67-69 (static) sha256:5df487d0144a514a7b1c7065451d29bf8646d204ac35f1a4cf91f34811886036

THE PORTFOLIO SETTINGS ACCESSOR SHALL return the process-wide cached PortfolioSettings singleton, building it from the environment on first use only.

Derives from maverick.portfolio.config.get-portfolio-settings

<a id="bawan.portfolio.data"></a>
### bawan.portfolio.data — Portfolio Data

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.portfolio.data.md
- citations:
- maverick-mcp/maverick/portfolio/data.py:245-253 (static) sha256:bde027d9d311d1a1473b7e802541fa0015078d33a8f8d2ed12d13d84afc9d635
- maverick-mcp/maverick/portfolio/data.py:231-242 (static) sha256:26f7dd8f14bbc991f1c0ffde5afa5e431ff14ee2a8216365a0d57a60f0c26f84
- maverick-mcp/maverick/portfolio/data.py:101-136 (static) sha256:4aceea7110f02cbace397fdfb5af9e1a26716d89a7cf8c08859ce419b6ffb238
- maverick-mcp/maverick/portfolio/data.py:139-150 (static) sha256:0fb5516cbc1ab9ff4d0a0a34992b177c3d40f7c41d7c72b34470e8639809453a
- maverick-mcp/maverick/portfolio/data.py:196-203 (static) sha256:963ba841e680d056c8b4bd409c7aae870a74cbbd829db06a081c86f49ee97c1f
- maverick-mcp/maverick/portfolio/data.py:206-228 (static) sha256:3478396d42d8827a4457ce61d6dc8dd7028a1b311553dcd316bd4aad6b8a4e17

WHEN positions are cleared, THE PERSISTENCE LAYER SHALL delete every position in the portfolio and return the number of rows removed; WHEN a position is deleted, THE PERSISTENCE LAYER SHALL remove the row for that ticker within the portfolio and return whether a row was actually removed; WHEN a portfolio is requested for a (user_id, name) pair, THE PERSISTENCE LAYER SHALL return the existing row id or create it idempotently — dialect-native ON CONFLICT DO NOTHING on SQLite and PostgreSQL, a nested transaction with an IntegrityError re-check elsewhere — so repeat calls never create duplicates even under a concurrent first-create race, and raise RuntimeError if the row still cannot be found or created afterwards; WHEN a portfolio must be locked before position reads, THE PERSISTENCE LAYER SHALL get-or-create the portfolio row and lock it with SELECT ... FOR UPDATE until commit or rollback; PostgreSQL serializes position mutations with this row lock, while SQLite ignores FOR UPDATE and relies on sqlite_immediate sessions instead; WHEN positions are read for a portfolio, THE PERSISTENCE LAYER SHALL return every position belonging to that portfolio id, ordered by ticker, reconstructed as PositionPayload values; WHEN a position is upserted, THE PERSISTENCE LAYER SHALL insert it if the ticker does not yet exist in the portfolio, or update the existing row in place if it does, so the same (portfolio, ticker) pair never produces duplicate rows.

Derives from maverick.portfolio.data.clear-positions, maverick.portfolio.data.delete-position, maverick.portfolio.data.get-or-create-portfolio, maverick.portfolio.data.lock-portfolio, maverick.portfolio.data.read-positions, maverick.portfolio.data.upsert-position

<a id="bawan.portfolio.journal"></a>
### bawan.portfolio.journal — Trade Journal

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.portfolio.journal.md
- citations:
- maverick-mcp/maverick/portfolio/journal.py:136-170 (static) sha256:f46298c49540bbf56b8863296323c11892f69767cab9ed57961e4863bfb2d4a6
- maverick-mcp/maverick/portfolio/journal.py:225-231 (static) sha256:9725f75ba95870d64ecd01c6845873e43c49fad6c9afb1333748b69b45dd088f
- maverick-mcp/maverick/portfolio/journal.py:309-317 (static) sha256:bcffc03954bd5571387624f4dddfecd3db692a979656b716cac7db484724b369
- maverick-mcp/maverick/portfolio/journal.py:298-306 (static) sha256:c2e8b0a1bb3cd08887487f3d57f8420bf8730327855f34882fac1697b67798b4
- maverick-mcp/maverick/portfolio/journal.py:173-178 (static) sha256:e9447032b0fed938d605783781ba66b0ac17ce5414494d946731ae05dca7a0d5
- maverick-mcp/maverick/portfolio/journal.py:209-222 (static) sha256:1b6f35059269f47f7f578368afaa56a88ca86a23e6d46f0cd4cdfa614f7b235a
- maverick-mcp/maverick/portfolio/journal.py:181-206 (static) sha256:0c5ff66f5b2095901e94ada882b677728c40d769c50f86cce79bae5a722bcc19
- maverick-mcp/maverick/portfolio/journal.py:248-295 (static) sha256:e4521af8e17cb08a5a67e3f1191abfdfe4e06283443f6529b68fc5460706e640

WHEN a new trade is inserted, THE JOURNAL STORAGE SHALL persist it with the symbol uppercased and the side lowercased, status set to 'open', and RETURN the stored entry as a payload; WHEN strategy performance is recomputed, THE JOURNAL STORAGE SHALL return every closed journal entry, leaving tag filtering to the caller; WHEN strategies are compared, THE JOURNAL STORAGE SHALL return every strategy's performance row ranked by expectancy descending; WHEN performance is looked up by strategy tag, THE JOURNAL STORAGE SHALL return the stored payload, or None when the tag has no row; WHEN a journal entry is looked up by primary key, THE JOURNAL STORAGE SHALL return the entry payload, or None when no such entry exists; WHEN trades are queried by optional symbol (uppercased) and status, THE JOURNAL STORAGE SHALL return matching entries ordered newest entry date first, leaving limit slicing and strategy-tag filtering to the caller in Python; WHEN an entry is closed, THE JOURNAL STORAGE SHALL write the caller-provided exit price, exit date, P&L, and notes, set the entry status to 'closed', and RETURN the updated entry payload; validation of existence and open status is the caller's job; WHEN aggregated performance is recorded for a strategy tag, THE JOURNAL STORAGE SHALL insert a new row or update the existing one for that unique tag and RETURN the stored payload.

Derives from maverick.maverick.portfolio.journal.insert-trade, maverick.maverick.portfolio.journal.read-closed-trades, maverick.maverick.portfolio.journal.read-strategy-performance-ranked, maverick.maverick.portfolio.journal.read-strategy-performance, maverick.maverick.portfolio.journal.read-trade, maverick.maverick.portfolio.journal.read-trades, maverick.maverick.portfolio.journal.update-trade-close, maverick.maverick.portfolio.journal.upsert-strategy-performance

<a id="bawan.portfolio.ledger"></a>
### bawan.portfolio.ledger — Position Ledger

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.portfolio.ledger.md
- citations:
- maverick-mcp/maverick/portfolio/ledger.py:68-134 (static) sha256:87781bfde178845ed8712a9d37208aeb30910067f3848d9a9502b376473fbb45
- maverick-mcp/maverick/portfolio/ledger.py:217-248 (static) sha256:bd2d8da994b8d8ef4b2ce17aad32baad0be12f3f97bedce0ae3f94020403996c
- maverick-mcp/maverick/portfolio/ledger.py:251-318 (static) sha256:7edb968c826451aa34873f47ba277df5e39fb7c5468db9241f961a4a87596898
- maverick-mcp/maverick/portfolio/ledger.py:194-214 (static) sha256:808d86d416866b01aa2e51f179e94d9f3b4645ce80dac020c6a3df1db916d5ce
- maverick-mcp/maverick/portfolio/ledger.py:137-184 (static) sha256:f9498d2309005717bc18d8e48821cf854187a659be376680360b53dcbc27a796
- maverick-mcp/maverick/portfolio/ledger.py:54-65 (static) sha256:983b0e7c4b7192f8077d35b704b8d3b6ba451b3cfbfe7c84bd55f741cbee320d

WHEN shares are added to an existing position or a new one is created, THE POSITION LEDGER SHALL compute the new average cost as (stored total cost + shares * price) / new total shares, round shares and costs to the storage scales, reject non-positive shares or prices and results rounding to zero, uppercase the ticker, keep the earlier purchase date on merge, and ignore notes for existing positions; WHEN aggregate metrics are requested, THE POSITION LEDGER SHALL total invested cost, value, P&L, P&L percent, and position count across all positions, valuing any ticker missing from the price map at its own average cost basis so unpriced positions contribute zero P&L rather than being dropped; WHEN a portfolio snapshot is built, THE POSITION LEDGER SHALL return priced positions, aggregate metrics, and sector exposure fractions (rounded to 4 places), leaving per-position price fields empty for failed quotes while metrics and sector exposure fall back to average cost basis, and bucketing unclassified positions under 'Unknown'; WHEN a position is valued at a current price, THE POSITION LEDGER SHALL return (current value, unrealized P&L, unrealized P&L percent), each quantized to 0.01 with ROUND_HALF_UP, and report a 0.00 percent instead of dividing by zero when total cost is zero; WHEN shares are sold from a position, THE POSITION LEDGER SHALL round the sale amount to the share scale before subtracting, keep the average cost basis unchanged on partial sales with total cost = remaining shares * basis, and fully close the position (returning None plus a RemoveResult reporting the actually-held shares as removed) when shares is None or the remainder rounds to zero; IF a purchase's rounded total cost, share count, or average cost basis is zero or negative, THEN THE POSITION LEDGER SHALL raise a 'Position too small' ValueError, since PositionPayload requires all three to be positive.

Derives from maverick.maverick.portfolio.ledger.add-shares, maverick.maverick.portfolio.ledger.portfolio-metrics, maverick.maverick.portfolio.ledger.portfolio-snapshot-values, maverick.maverick.portfolio.ledger.position-value, maverick.maverick.portfolio.ledger.remove-shares, maverick.maverick.portfolio.ledger.require-storable

<a id="bawan.portfolio.risk"></a>
### bawan.portfolio.risk — Risk Management

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.portfolio.risk.md
- citations:
- maverick-mcp/maverick/portfolio/risk.py:134-201 (static) sha256:074cba2e1cef8f1d3a7712f9e3814eb28a4af419943eb1913121f90e810b824e
- maverick-mcp/maverick/portfolio/risk.py:396-444 (static) sha256:4f741b2b2f4666c5d46058e42eda225005937171adbcc736057ebbd888e2a342
- maverick-mcp/maverick/portfolio/risk.py:81-126 (static) sha256:919f99268112b921cd4a375b8a9e13f0e2065e829a4a92eac605a9aa04df49f4
- maverick-mcp/maverick/portfolio/risk.py:261-332 (static) sha256:1da5d1a047cd04dfc446957c23373f479808d82ec44e9c07613ae484092bc41f
- maverick-mcp/maverick/portfolio/risk.py:227-253 (static) sha256:89bcde668ddd260d11145f47bd28f4c8047dbccfc970825fa3fc668288953601
- maverick-mcp/maverick/portfolio/risk.py:209-224 (static) sha256:f6be0c4eb290bc1bc31049026e1fc4060990515ad158d7c5f1781f0d0c07a62c

WHEN a prospective purchase is risk-checked, THE RISK ENGINE SHALL reject non-finite or non-positive share counts and prices, merge the new shares into an existing holding at weighted-average cost (or append a new exposure with sector 'Unknown' when unheld), and RETURN the current versus projected dashboards plus the new position's value and share of the projected portfolio; WHEN a market regime is classified from a price series, VIX level, and optional breadth ratio, THE RISK ENGINE SHALL combine the four factor scores with weights 0.35 trend, 0.25 volatility, 0.25 momentum, and 0.15 breadth, and RETURN the regime (transitional below 0.45 confidence, choppy when trend and volatility are weak, otherwise bull or bear) with confidence, per-factor drivers, and votes; WHEN the dashboard is computed from position exposures, THE RISK ENGINE SHALL report total value, sector concentration fractions (including an 'Unknown' sector bucket), max sector percentage, parametric 95% and 99% VaR using configured z-scores, total P&L versus cost basis, and position count; an empty portfolio yields an all-zero dashboard; WHEN alerts are generated, THE RISK ENGINE SHALL emit critical or warning concentration alerts for sectors over the configured thresholds (skipping the 'Unknown' bucket), warning sizing alerts for positions over the position-size threshold, and a warning drawdown alert when the portfolio is down from cost basis beyond the loss threshold; alerts are computed on demand and never persisted; WHEN regime-adjusted sizing is requested, THE RISK ENGINE SHALL validate the inputs, scale the risk percent by the regime's configured multiplier (unknown regimes default to 1.0), and RETURN the share count (floored to an integer from risk amount divided by per-share risk), position value, risk amount, and adjusted risk percent; IF account size, entry price, or stop loss is not finite and greater than zero, or risk percent is not finite and nonnegative, THEN THE RISK ENGINE SHALL raise a ValueError before any market-data I/O or sizing calculation.

Derives from maverick.maverick.portfolio.risk.check-position-risk, maverick.maverick.portfolio.risk.classify-regime, maverick.maverick.portfolio.risk.compute-dashboard, maverick.maverick.portfolio.risk.generate-alerts, maverick.maverick.portfolio.risk.regime-adjusted-size, maverick.maverick.portfolio.risk.validate-regime-sizing-inputs

<a id="bawan.portfolio.service"></a>
### bawan.portfolio.service — Portfolio Service

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.portfolio.service.md
- citations:
- maverick-mcp/maverick/portfolio/service.py:144-190 (static) sha256:c09af77e3537a7a069e99f3e6d6f4016d9d06db83d92e47abd3077263ee7b6a7
- maverick-mcp/maverick/portfolio/service.py:283-291 (static) sha256:78b64e5be8d2cf5bbda6580e22a6f28f336e95f53ded0af5d7b221180a7b8f96
- maverick-mcp/maverick/portfolio/service.py:417-443 (static) sha256:e7830b6f83aa2b4846a73c8577aca8279183df053db461f2b204d65c288b0632
- maverick-mcp/maverick/portfolio/service.py:221-229 (static) sha256:45373bfe8562ece204b5ce15e2e7140ec56ac54794dd4a7176d099a6011f35db
- maverick-mcp/maverick/portfolio/service.py:313-329 (static) sha256:0ac06e8d14880ffebed59fd4ed32ca1500aaf488eb3d34500537a3cfc506ae74
- maverick-mcp/maverick/portfolio/service.py:295-311 (static) sha256:4db063eaca08cfbb467bdedbd4304aeed7d735f7fdb532af8c895cf5c8576096
- maverick-mcp/maverick/portfolio/service.py:356-385 (static) sha256:2d0c57c04a55d8755bc6a9c85717ef633a05c0368e829115dfc054a529346faa
- maverick-mcp/maverick/portfolio/service.py:243-261 (static) sha256:704bd17f73065fab072860e70451af0d06e2976584bd128f1a5036fe3f09cadb
- maverick-mcp/maverick/portfolio/service.py:263-281 (static) sha256:996c0b6fcb7d00d20dc0f571bbe4e3383c1cfd59161466640a07633e4ca9bdab
- maverick-mcp/maverick/portfolio/service.py:445-459 (static) sha256:af3f17480e8e654db8a8eba6b84fc61a286db1c0728e00f307616f342fadd82c
- maverick-mcp/maverick/portfolio/service.py:461-467 (static) sha256:a357b13943d3445d4302fd0ddbb94a9f12671d8a929fd7f44f0dde18e52e93b0
- maverick-mcp/maverick/portfolio/service.py:409-415 (static) sha256:a0767f0c94aa234d2f85a36c6451fa54d4c0b71d914f1419733adc59979ea389
- maverick-mcp/maverick/portfolio/service.py:105-115 (static) sha256:ff1de5f61307fb77842050cee76ce549f279a67b4c847f2ce43d4e4ba20008cd
- maverick-mcp/maverick/portfolio/service.py:192-219 (static) sha256:60eed93c4d757fe25beb19db149e539794b4855b020e3d9e76509975fcadb6ed
- maverick-mcp/maverick/portfolio/service.py:387-405 (static) sha256:8af889e158d61be1de461078958409177e31f53304ea2ae8f4eac71c79191741
- maverick-mcp/maverick/portfolio/service.py:125-129 (static) sha256:977f2f627325cdb0f822691beb86147361e9299c1aef02ff51b82fa43787a2e0
- maverick-mcp/maverick/portfolio/service.py:117-123 (static) sha256:cf89cd02f0296eb6fb4fb9efc2fe5b8c71c950a19c9282d30e1a219ed8b912d2

WHEN shares are added to a portfolio, THE PORTFOLIO SERVICE SHALL validate ticker/shares/price, default the purchase date to today, resolve the sector via market data when unknown, and inside an IMMEDIATE transaction lock the portfolio, re-read holdings, merge via the ledger's add_shares, and upsert the updated position; IF the caller omits tickers for a portfolio analysis, THE PORTFOLIO SERVICE SHALL auto-fill them from the portfolio's holdings, and raise a ValueError when fewer than 2 positions exist; WHEN a prospective purchase is risk-checked, THE PORTFOLIO SERVICE SHALL reuse the existing holding's sector or resolve it via market data, fetch live prices, and delegate to service_risk.check_position_risk with the resolved sector; WHEN a portfolio is cleared, THE PORTFOLIO SERVICE SHALL lock the portfolio row in an IMMEDIATE transaction and delete every position row, returning the number of positions removed; WHEN a ticker comparison is requested, THE PORTFOLIO SERVICE SHALL resolve the tickers (auto-filling from the portfolio when omitted), delegate to analysis.compare_tickers, and attach portfolio_context to the result when auto-fill was used; WHEN a correlation analysis is requested, THE PORTFOLIO SERVICE SHALL resolve the tickers (auto-filling from the portfolio when omitted), delegate the market-data work to analysis.correlation_analysis, and stamp a portfolio_context field onto the result when auto-fill was used; WHEN the portfolio holds the analyzed ticker, THE PORTFOLIO SERVICE SHALL compute value, unrealized P&L, and percent via the ledger's Decimal position_value at the current price, recommend averaging down below cost basis or taking partial profits above 20 percent gain (otherwise hold), and return None when the ticker is not held; WHEN quotes are fetched for a list of tickers, THE PORTFOLIO SERVICE SHALL fetch them concurrently under a semaphore capped at 4, and a failed quote is logged and simply absent from the result map rather than failing the whole fetch; WHEN a portfolio snapshot is requested, THE PORTFOLIO SERVICE SHALL read stored positions, fetch live prices, compute priced positions plus aggregate metrics and sector exposure via the ledger's portfolio_snapshot_values, and stamp an as_of UTC timestamp on the PortfolioSnapshot; WHEN regime-adjusted sizing is requested, THE PORTFOLIO SERVICE SHALL delegate entirely to service_risk.get_regime_adjusted_sizing with the market-data service and portfolio settings; WHEN risk alerts are requested, THE PORTFOLIO SERVICE SHALL read stored positions, fetch live prices, and delegate to service_risk.get_risk_alerts with the portfolio settings; WHEN the risk dashboard is requested, THE PORTFOLIO SERVICE SHALL read stored positions, fetch live prices, and delegate to service_risk.get_risk_dashboard with the portfolio settings; IF a ticker is empty, contains non-alphanumeric characters, or exceeds 10 characters after trimming and uppercasing, THEN THE PORTFOLIO SERVICE SHALL raise a ValueError; otherwise it returns the uppercased ticker; WHEN shares are removed from a portfolio, THE PORTFOLIO SERVICE SHALL raise a ValueError when the ticker is not held, otherwise lock the portfolio in an IMMEDIATE transaction, apply ledger_remove_shares, delete the row when the position fully closes, or upsert the remainder; WHEN a risk-adjusted analysis is requested, THE PORTFOLIO SERVICE SHALL normalize the ticker, delegate the market-data and indicator work to analysis.risk_adjusted_analysis, and attach the existing-position P&L block when the portfolio already holds the ticker; IF a price is not positive or exceeds the configured max_price, THEN THE PORTFOLIO SERVICE SHALL raise a ValueError describing the violation; IF shares are not positive or exceed the configured max_shares, THEN THE PORTFOLIO SERVICE SHALL raise a ValueError describing the violation.

Derives from maverick.maverick.portfolio.service.add-position, maverick.maverick.portfolio.service.autofill-tickers, maverick.maverick.portfolio.service.check-position-risk, maverick.maverick.portfolio.service.clear-portfolio, maverick.maverick.portfolio.service.compare-tickers, maverick.maverick.portfolio.service.correlation-analysis, maverick.maverick.portfolio.service.existing-position-block, maverick.maverick.portfolio.service.fetch-quote-prices, maverick.maverick.portfolio.service.get-portfolio, maverick.maverick.portfolio.service.get-regime-adjusted-sizing, maverick.maverick.portfolio.service.get-risk-alerts, maverick.maverick.portfolio.service.get-risk-dashboard, maverick.maverick.portfolio.service.normalize-ticker, maverick.maverick.portfolio.service.remove-position, maverick.maverick.portfolio.service.risk-adjusted-analysis, maverick.maverick.portfolio.service.validate-price, maverick.maverick.portfolio.service.validate-shares

<a id="bawan.portfolio.service-journal"></a>
### bawan.portfolio.service-journal — Portfolio Journal Service

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.portfolio.service-journal.md
- citations:
- maverick-mcp/maverick/portfolio/service_journal.py:108-141 (static) sha256:23e2339ab62d7a6d8d3f4766da4753950e3c88d9c61ec107c8672b5d4f7ea6d2
- maverick-mcp/maverick/portfolio/service_journal.py:143-199 (static) sha256:1df9678ab412522fa9534c576cbf019a986325b2fd7b483bab3fbd237cd86572
- maverick-mcp/maverick/portfolio/service_journal.py:332-339 (static) sha256:ea8a31cc02ba87185bc1a12c9f3bf9e8c74af2197a3e25d8ce0c681d00af1fac
- maverick-mcp/maverick/portfolio/service_journal.py:321-330 (static) sha256:c4d974cce8840129aeb72dbc3041b616636a43fe84b78d604c18ccd2a51d333f
- maverick-mcp/maverick/portfolio/service_journal.py:293-300 (static) sha256:b2de07f62facbd0fd5e77250bded5ae8701953100bc005621d52ea711ff0c278
- maverick-mcp/maverick/portfolio/service_journal.py:272-291 (static) sha256:ceeca0ffb317106c53380d31e0f1d00998913460d35b95c860d5f10f821537aa
- maverick-mcp/maverick/portfolio/service_journal.py:203-268 (static) sha256:a8960eb0155ba0f3c9efb0fabda05d4b7da4fedc53c4068502d18cd26b19bf57
- maverick-mcp/maverick/portfolio/service_journal.py:302-319 (static) sha256:68fcf6eafedc28939d4855ce316c99c5788a8ea0083f232922b3e1435dbd3eba
- maverick-mcp/maverick/portfolio/service_journal.py:62-64 (static) sha256:63861c58453487ef8de8edcd1b2930416a539acf743622c7ed3ce15a8d01dbb6

WHEN a trade is journaled, THE JOURNAL SERVICE SHALL reject sides other than long/short, require finite positive entry price and shares, resolve the entry date as UTC, and insert the entry via the journal layer, returning the stored payload; WHEN a trade is closed, THE JOURNAL SERVICE SHALL require a finite positive exit price, reject missing or already-closed entries and exit dates preceding entry dates, compute side-aware Decimal P&L quantized to cents, merge new notes onto existing ones, persist the close, then recompute each tagged strategy's performance (log-and-continue on recompute failure); WHEN strategies are compared, THE JOURNAL SERVICE SHALL return every stored strategy-performance payload in its ranked order from a read-only scope; WHEN strategy performance is requested for a tag, THE JOURNAL SERVICE SHALL return the stored aggregate payload from a read-only scope, or None when the strategy has never been computed; WHEN a journal entry is fetched by id, THE JOURNAL SERVICE SHALL return its payload from a read-only scope, or None when no entry with that id exists; WHEN trades are listed, THE JOURNAL SERVICE SHALL read symbol/status-filtered entries in a read-only scope, apply an in-memory strategy-tag filter when given, and truncate the result to the requested limit or the configured journal_list_default_limit; WHEN a strategy's performance is recomputed, THE JOURNAL SERVICE SHALL re-aggregate from scratch over every closed trade tagged with the strategy — win/loss counts and P&L totals, average win/loss, expectancy from win and loss rates, and profit factor (infinite when there are wins but no losses, else 0.0) — all in Decimal quantized to cents, and upsert the result under period 'all_time'; WHEN a trade is reviewed, THE JOURNAL SERVICE SHALL return the full entry plus a side-aware pnl_pct (percent gain/loss versus entry price, quantized to cents), leaving pnl_pct None unless the trade has an exit price and entry price; missing entries yield None; IF a named monetary or share value is not finite or is not greater than zero, THEN THE JOURNAL SERVICE SHALL raise a ValueError naming the field.

Derives from maverick.maverick.portfolio.service-journal.add-trade, maverick.maverick.portfolio.service-journal.close-trade, maverick.maverick.portfolio.service-journal.compare-strategies, maverick.maverick.portfolio.service-journal.get-strategy-performance, maverick.maverick.portfolio.service-journal.get-trade, maverick.maverick.portfolio.service-journal.list-trades, maverick.maverick.portfolio.service-journal.recompute-strategy, maverick.maverick.portfolio.service-journal.review-trade, maverick.maverick.portfolio.service-journal.validate-positive

<a id="bawan.portfolio.service-risk"></a>
### bawan.portfolio.service-risk — Portfolio Risk Service

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.portfolio.service-risk.md
- citations:
- maverick-mcp/maverick/portfolio/service_risk.py:96-119 (static) sha256:c42356792370b3822f52ecd9ad0bd6bf2a911d525268fd78f22c6d3e86669a26
- maverick-mcp/maverick/portfolio/service_risk.py:122-134 (static) sha256:611cc621583fcc24b4d1ad12794b9879094108ec3249910cdb49eccb82d1c784
- maverick-mcp/maverick/portfolio/service_risk.py:137-146 (static) sha256:061824b5a2a20eb0ff970c6c6bd788b1086786e536dd5084ed9c4f5271c8456b
- maverick-mcp/maverick/portfolio/service_risk.py:49-69 (static) sha256:eba60bbd6be62c55a846ef4400b68f178f8e33d0aafad3a6b078569f0c80535a
- maverick-mcp/maverick/portfolio/service_risk.py:30-46 (static) sha256:ebca009955d13165ae3a73eac7bb06d72a5d5ba54db68b35b60669d57c5cccef

WHEN the market regime is detected, THE RISK SERVICE SHALL fetch SPY price history over the configured lookback window and classify its Close series via risk.classify_regime with the default VIX, falling back to settings.risk_regime_default_fallback on any fetch failure, empty frame, or missing Close column; WHEN regime-adjusted sizing is requested, THE RISK SERVICE SHALL first validate the sizing inputs, detect the current regime from SPY history, and delegate to the pure risk.regime_adjusted_size with the detected regime; WHEN risk alerts are generated, THE RISK SERVICE SHALL convert positions plus prices to exposures, run the pure risk.generate_alerts, and RETURN a RiskAlertsResult carrying the alert list, its count, and the exposure count; WHEN positions are converted to exposures, THE RISK SERVICE SHALL value every position (a ticker missing from the price map falls back to its own average cost basis and is never dropped), convert Decimal values to floats, and bucket positions with a NULL persisted sector under 'Unknown'; WHEN a ticker's sector is resolved, THE RISK SERVICE SHALL fetch fundamentals and normalize an empty or whitespace sector to None, and on any provider failure log a warning and return None so position writes never depend on the fundamentals provider.

Derives from maverick.maverick.portfolio.service-risk.detect-market-regime, maverick.maverick.portfolio.service-risk.get-regime-adjusted-sizing, maverick.maverick.portfolio.service-risk.get-risk-alerts, maverick.maverick.portfolio.service-risk.positions-to-exposures, maverick.maverick.portfolio.service-risk.resolve-sector

<a id="bawan.portfolio.service-watchlist"></a>
### bawan.portfolio.service-watchlist — Portfolio Watchlist Service

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.portfolio.service-watchlist.md
- citations:
- maverick-mcp/maverick/portfolio/service_watchlist.py:70-85 (static) sha256:1f4033799d535db3b3bc961692ce1eba3994dd74e8bda8db29fbde8e1229b5d6
- maverick-mcp/maverick/portfolio/service_watchlist.py:144-173 (static) sha256:668fb9d927ec172c9632ea95541f4f510336b1d5dbf54843948d79eae39251a3
- maverick-mcp/maverick/portfolio/service_watchlist.py:55-67 (static) sha256:e9ea4d3f9887a45621141eeef1801072aadfd10c5fb7d6d196319978c6e3a641
- maverick-mcp/maverick/portfolio/service_watchlist.py:108-132 (static) sha256:22f9d67270c469ab881682dc027b399a0c26ec53ae58c242f57a2cf3947da902
- maverick-mcp/maverick/portfolio/service_watchlist.py:43-52 (static) sha256:0f4a64cd599e19dd2c43b632b536bafffedf45445a767af08351b31a973f80d6
- maverick-mcp/maverick/portfolio/service_watchlist.py:88-105 (static) sha256:5f905108936cad7acfa2b9ea099c3e79f99e20c786c0188f36ed5f5b2de020cd

WHEN a symbol is added to a watchlist, THE WATCHLIST SERVICE SHALL raise a ValueError when the watchlist does not exist, otherwise insert the item with optional notes inside a write session and return the item payload; WHEN a watchlist brief is requested, THE WATCHLIST SERVICE SHALL raise a ValueError when the watchlist does not exist, read its items, fetch live quotes, and RETURN a brief pairing each symbol with its days-on-watchlist, notes, and current price (None when the quote failed), plus the item count; WHEN a watchlist is created, THE WATCHLIST SERVICE SHALL ensure the schema exists and persist a new watchlist with the given name and optional description inside a write session, returning its payload; WHEN watchlist quotes are fetched, THE WATCHLIST SERVICE SHALL fetch them concurrently under a semaphore capped at 4 and RETURN a float-valued price map; a failed quote is logged and simply absent from the result, never fatal (floats suffice because watchlist items carry no cost basis); WHEN watchlists are listed, THE WATCHLIST SERVICE SHALL ensure the schema exists and return every watchlist payload read in a read-only session scope; WHEN a symbol is removed from a watchlist, THE WATCHLIST SERVICE SHALL raise a ValueError when the watchlist does not exist, delete the item inside a write session, and RETURN a WatchlistRemoveResult reporting the uppercased symbol and whether a row was actually removed.

Derives from maverick.maverick.portfolio.service-watchlist.add-item, maverick.maverick.portfolio.service-watchlist.brief, maverick.maverick.portfolio.service-watchlist.create-watchlist, maverick.maverick.portfolio.service-watchlist.fetch-quote-prices, maverick.maverick.portfolio.service-watchlist.list-watchlists, maverick.maverick.portfolio.service-watchlist.remove-item

<a id="bawan.portfolio.tools"></a>
### bawan.portfolio.tools — Portfolio Tools

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.portfolio.tools.md
- citations:
- maverick-mcp/maverick/portfolio/tools.py:374-396 (static) sha256:e907a99ee280476b51df5171153c067deae930d1b887ee6c6ad38870f2d2562c
- maverick-mcp/maverick/portfolio/tools.py:74-97 (static) sha256:066b7a7949a42ac15f6e3a93b45823f843c1d03ef5274930f435dd0fbc6c57aa
- maverick-mcp/maverick/portfolio/tools.py:238-257 (static) sha256:069b03ede1c3dca46bd6cf17d137bf55772f0f8215799940db2ae548583dc093
- maverick-mcp/maverick/portfolio/tools.py:137-153 (static) sha256:dc208019dd3ed9d971eac3ea2713344f474493d929318116e6d045a3de4a0779
- maverick-mcp/maverick/portfolio/tools.py:176-191 (static) sha256:3a60538948bebab46da538f10424b9068a3a81ccea4c872405478317f65aef73
- maverick-mcp/maverick/portfolio/tools.py:194-212 (static) sha256:7eb556f938d7cbe1690d3f6ef3138d025513ad021c078e26d34e934de8de6e87
- maverick-mcp/maverick/portfolio/tools.py:100-112 (static) sha256:327202684d2e02e297bb79a778661587d9a0b561093d7673fbbc8d733008c9a1
- maverick-mcp/maverick/portfolio/tools.py:260-277 (static) sha256:a09754b5cb40b0e350cd843106285ee8562dbde647713e7ad39a5aa7e65fa7d7
- maverick-mcp/maverick/portfolio/tools.py:280-303 (static) sha256:e8b672a515a5c744360215f50f4bbf1fb1063378a24f5e5be3b4aa7d7849f098
- maverick-mcp/maverick/portfolio/tools.py:215-235 (static) sha256:7f048cebb46e87a9a7ee289bb6f73c248953a312b872fb4f3412533b2385e2a5
- maverick-mcp/maverick/portfolio/tools.py:115-134 (static) sha256:79431c338ef33e277079f556a3401db35759b783302651c36c536af5f44b7857
- maverick-mcp/maverick/portfolio/tools.py:156-173 (static) sha256:9aa5d68c54870ccba1b46bc785282402a5cd66044fc1c49933a6a9a2d96d1d12
- maverick-mcp/maverick/portfolio/tools.py:334-346 (static) sha256:0d094d13a9e8fa89aac61043302e2d714575c21132bd3df7928dd550cbab50f4
- maverick-mcp/maverick/portfolio/tools.py:361-371 (static) sha256:1441b373c104f4f6f557742c461cad4335a891e24b7f9af0b4f21034715fa77e
- maverick-mcp/maverick/portfolio/tools.py:319-331 (static) sha256:240117ce243a4e50360c9bd3093472b559874016f7bd1f84c0420740aa3e28fc
- maverick-mcp/maverick/portfolio/tools.py:306-316 (static) sha256:b814dae2e915cdc8478344f1d3b672a4ff3c2c624a42b4f0d055eaa4331a3c6f
- maverick-mcp/maverick/portfolio/tools.py:349-358 (static) sha256:ac22b12d5c33c3ead1d00a452dec42b2cb42d71cb47df08f595d5424123a5aea
- maverick-mcp/maverick/portfolio/tools.py:416-446 (static) sha256:e7734003f76c140eb675a18b2fdb68c18881002798b8156cec7e559d011ad553
- maverick-mcp/maverick/portfolio/tools.py:68-71 (static) sha256:66f484e98980d3592e412b8d688be9f794b83ada817ec70773d55a5bd540f703

WHEN the portfolio://my-holdings resource is read, THE PORTFOLIO TOOL LAYER SHALL return a JSON string of the default user's and default portfolio's live-priced snapshot, stamped with status=success plus uri, description, and mimeType=application/json, for AI context rather than direct user invocation; on failure it SHALL return a JSON error envelope with the same uri instead of raising; WHEN portfolio_add_position is invoked, THE PORTFOLIO TOOL LAYER SHALL convert shares and purchase price to Decimal via str() and delegate to PortfolioService.add_position (add-or-average semantics), returning a success envelope with the position payload; any exception is caught and returned as a status=error envelope rather than propagating; WHEN portfolio_check_position_risk is invoked, THE PORTFOLIO TOOL LAYER SHALL delegate to PortfolioService.check_position_risk (current versus projected portfolio risk if the shares were added at the entry price) and return the payload with status=success and portfolio_name; errors become status=error; WHEN portfolio_clear_portfolio is invoked without confirm=True, THE PORTFOLIO TOOL LAYER SHALL refuse with a status=error envelope ('Must set confirm=True to clear portfolio'); WHEN confirm is True it SHALL delete every position via PortfolioService.clear_portfolio and return the cleared count; errors become status=error; WHEN portfolio_compare_tickers is invoked, THE PORTFOLIO TOOL LAYER SHALL delegate to PortfolioService.compare_tickers for the given tickers — or the portfolio's own holdings (which requires at least 2) when tickers is omitted — returning the payload with status=success; errors become status=error; WHEN portfolio_correlation_analysis is invoked, THE PORTFOLIO TOOL LAYER SHALL delegate to PortfolioService.correlation_analysis for the given tickers — or the portfolio's holdings (requiring at least 2) when tickers is omitted — returning the correlation matrix and diversification payload with status=success; errors become status=error; WHEN portfolio_get_my_portfolio is invoked, THE PORTFOLIO TOOL LAYER SHALL return the full snapshot from PortfolioService.get_portfolio (every position plus live-priced metrics) with status=success merged into the payload; errors become a status=error envelope; WHEN portfolio_get_regime_adjusted_sizing is invoked, THE PORTFOLIO TOOL LAYER SHALL delegate to PortfolioService.get_regime_adjusted_sizing, which scales the position by the SPY-detected market regime (bull = full risk, choppy/transitional = 75%, bear = 50%), and return the payload with status=success; errors become status=error; WHEN portfolio_get_risk_alerts is invoked, THE PORTFOLIO TOOL LAYER SHALL return alert_count plus serialized alerts (sector concentration, oversized positions, drawdown breaches) with status=success, or — WHEN the portfolio holds zero positions — a status=empty envelope with an empty alerts list; errors become status=error; WHEN portfolio_get_risk_dashboard is invoked, THE PORTFOLIO TOOL LAYER SHALL return the dashboard (total value, sector concentration, parametric VaR 95/99, unrealized P&L) with status=success and portfolio_name, or — WHEN the portfolio holds zero positions — a status=empty envelope with an explanatory message; errors become status=error; WHEN portfolio_remove_position is invoked, THE PORTFOLIO TOOL LAYER SHALL remove the given share count from the ticker — converting it to Decimal only when provided — or the entire position when shares is omitted, returning the service result envelope with status=success; errors become status=error; WHEN portfolio_risk_adjusted_analysis is invoked, THE PORTFOLIO TOOL LAYER SHALL delegate to PortfolioService.risk_adjusted_analysis (ATR-based sizing/stop/target plus an existing-position block when the portfolio already holds the ticker) and return its payload with status=success; errors become status=error; WHEN portfolio_watchlist_add is invoked, THE PORTFOLIO TOOL LAYER SHALL delegate to PortfolioService.add_watchlist_item; repeat calls for the same symbol add another entry rather than replacing it, and the item payload is returned with status=success; errors become status=error; WHEN portfolio_watchlist_brief is invoked, THE PORTFOLIO TOOL LAYER SHALL delegate to PortfolioService.watchlist_brief, returning per-symbol notes, days-on-watchlist, and the current market-data price, with status=success; errors become status=error; WHEN portfolio_watchlist_create is invoked, THE PORTFOLIO TOOL LAYER SHALL delegate to PortfolioService.create_watchlist, whose name must be unique, and return the created watchlist payload with status=success; errors become status=error; WHEN portfolio_watchlist_list is invoked, THE PORTFOLIO TOOL LAYER SHALL return every watchlist's ids, names, and descriptions in creation order with status=success and the watchlist count; errors become status=error; WHEN portfolio_watchlist_remove is invoked, THE PORTFOLIO TOOL LAYER SHALL delegate to PortfolioService.remove_watchlist_item and return the removal result with status=success; errors become status=error; WHEN register is called, THE PORTFOLIO TOOL LAYER SHALL register all twenty-one portfolio tools on the FastMCP server — read-only analysis tools with read_only_hint=True; add_position, watchlist_create, watchlist_add, journal add/close with non-destructive add hints; remove_position destructive+non-idempotent; clear_portfolio destructive+idempotent; watchlist_remove destructive+idempotent (every matching row deleted per call) — and mount the portfolio://my-holdings resource; WHEN configure has not been called, THE PORTFOLIO TOOL LAYER SHALL raise RuntimeError('portfolio.tools: configure(service) was not called') instead of serving any request, otherwise return the wired service.

Derives from maverick.maverick.portfolio.tools.my-holdings-resource, maverick.maverick.portfolio.tools.portfolio-add-position, maverick.maverick.portfolio.tools.portfolio-check-position-risk, maverick.maverick.portfolio.tools.portfolio-clear-portfolio, maverick.maverick.portfolio.tools.portfolio-compare-tickers, maverick.maverick.portfolio.tools.portfolio-correlation-analysis, maverick.maverick.portfolio.tools.portfolio-get-my-portfolio, maverick.maverick.portfolio.tools.portfolio-get-regime-adjusted-sizing, maverick.maverick.portfolio.tools.portfolio-get-risk-alerts, maverick.maverick.portfolio.tools.portfolio-get-risk-dashboard, maverick.maverick.portfolio.tools.portfolio-remove-position, maverick.maverick.portfolio.tools.portfolio-risk-adjusted-analysis, maverick.maverick.portfolio.tools.portfolio-watchlist-add, maverick.maverick.portfolio.tools.portfolio-watchlist-brief, maverick.maverick.portfolio.tools.portfolio-watchlist-create, maverick.maverick.portfolio.tools.portfolio-watchlist-list, maverick.maverick.portfolio.tools.portfolio-watchlist-remove, maverick.maverick.portfolio.tools.register, maverick.maverick.portfolio.tools.require-service

<a id="bawan.portfolio.tools-journal"></a>
### bawan.portfolio.tools-journal — Portfolio Journal Tools

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.portfolio.tools-journal.md
- citations:
- maverick-mcp/maverick/portfolio/tools_journal.py:155-206 (static) sha256:1bbdab98bc67ea04e00d1a76119c9c9d1e0baf6c367428b86e6b8cbe03968901
- maverick-mcp/maverick/portfolio/tools_journal.py:53-93 (static) sha256:b255d6e700d1e11688a9f4094a85521d4dc39dd7c85b7ea75d53985bbc480a97
- maverick-mcp/maverick/portfolio/tools_journal.py:96-114 (static) sha256:b47fee69646720541df304acc7009125269fb89a1587cb5972f9eb4a80f27431
- maverick-mcp/maverick/portfolio/tools_journal.py:117-136 (static) sha256:a0eab1ddb2a1438b66c87807ac111d00fa04502dd61f17716b54b6d92d79a7cb
- maverick-mcp/maverick/portfolio/tools_journal.py:139-152 (static) sha256:e034d821de4f92b55c61b6c0ec7a4e7b7522a84ed7d826cbd44c39aea116d39f
- maverick-mcp/maverick/portfolio/tools_journal.py:34-40 (static) sha256:9497420412f28a019b5c4b6ad1f40654cbce186ed3b1fd777e87433cb47d9f9b

WHEN portfolio_get_strategy_performance is invoked with compare=True, THE JOURNAL TOOL LAYER SHALL return every strategy ranked by expectancy descending (mode=comparison, rank and total_trades=win_count+loss_count injected, strategy_tag ignored); WHEN compare is False it SHALL require a strategy_tag (else status=error 'strategy_tag is required when compare is False'), returning single-strategy win/loss/expectancy/profit-factor with total_trades injected and mode=single, or found=False with a 'close some trades with this tag first' message when no data exists; errors become status=error; WHEN portfolio_journal_add_trade is invoked with an entry_date, THE JOURNAL TOOL LAYER SHALL first validate it parses as ISO 8601 (date or datetime), returning a status=error envelope with an example-formatted message when it does not; otherwise it SHALL convert entry_price and shares to Decimal via str() (subcent precision, finite and positive enforced by the service) and record the open trade, naive dates as UTC, returning the _trade_payload; any service exception becomes status=error; WHEN portfolio_journal_close_trade is invoked, THE JOURNAL TOOL LAYER SHALL convert the exit price to Decimal via str() and delegate to JournalService.close_trade, which computes PnL automatically (long: exit-entry, short: entry-exit), multiplies by shares, rounds to cents ROUND_HALF_UP, and recomputes strategy performance for every trade tag; the result is returned via _trade_payload, and any exception becomes status=error; WHEN portfolio_journal_list_trades is invoked, THE JOURNAL TOOL LAYER SHALL delegate to JournalService.list_trades with optional symbol, status (open/closed), and strategy_tag filters plus a default limit of 50, newest entry date first, returning serialized trades and the count under status=success; errors become status=error; WHEN portfolio_journal_review is invoked, THE JOURNAL TOOL LAYER SHALL return the full trade detail — including the side-aware pnl_pct populated only once closed — with found=True and trade_status carrying the open/closed state; WHEN the service finds no entry it SHALL return status=success with found=False and the entry_id; errors become status=error; WHEN no journal_service was configured, THE JOURNAL TOOL LAYER SHALL raise RuntimeError('portfolio.tools: configure(service, journal_service) was not called with a journal_service') instead of serving any journal tool; otherwise return the wired service.

Derives from maverick.maverick.portfolio.tools-journal.portfolio-get-strategy-performance, maverick.maverick.portfolio.tools-journal.portfolio-journal-add-trade, maverick.maverick.portfolio.tools-journal.portfolio-journal-close-trade, maverick.maverick.portfolio.tools-journal.portfolio-journal-list-trades, maverick.maverick.portfolio.tools-journal.portfolio-journal-review, maverick.maverick.portfolio.tools-journal.require-journal-service

<a id="bawan.portfolio.watchlist"></a>
### bawan.portfolio.watchlist — Watchlist Management

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.portfolio.watchlist.md
- citations:
- maverick-mcp/maverick/portfolio/watchlist.py:151-178 (static) sha256:3f83515ad310d995223ed845c76f10b0eecfe00e10954f7c7584aae81c959abe
- maverick-mcp/maverick/portfolio/watchlist.py:119-148 (static) sha256:5add25605bf1301c8b3153a04a1b5e217760af6078fbce7699654c73571e67e4
- maverick-mcp/maverick/portfolio/watchlist.py:218-224 (static) sha256:7f63db8699e964e0838bd86e084534ec496e21ee7b81e754857ebdadb29f879e
- maverick-mcp/maverick/portfolio/watchlist.py:206-215 (static) sha256:ba3ab871b305e4a7af75ff81870ec758f8c409917d44d5db00eb428c97fa2ffb
- maverick-mcp/maverick/portfolio/watchlist.py:181-193 (static) sha256:d23411776e6509d7b2a145064dc6b6a4b9c3788323c5619fa03862b202954d81
- maverick-mcp/maverick/portfolio/watchlist.py:227-233 (static) sha256:c104ed6d4e15a20bf132c923cf32c799414e1f251d3973137d696941f8180c6c

WHEN an item is added, THE WATCHLIST STORE SHALL uppercase the symbol (matching legacy), stamp added_at with the current UTC time, and insert the row with NO existence check on watchlist_id and NO (watchlist_id, symbol) dedup — repeat calls for the same symbol create additional rows, faithful shipped legacy semantics — returning a WatchlistItemPayload with the inserted id and ISO-formatted added_at; WHEN a watchlist is created, THE WATCHLIST STORE SHALL insert the row inside a savepoint so an IntegrityError rolls back only that insert, and — WHEN the failure is a genuine duplicate (a row with that name now exists, matching legacy's unique watchlists.name) — raise ValueError('Watchlist name <name> already exists'); any other integrity failure (e.g. NOT NULL violation) must propagate unchanged rather than be mislabeled as a duplicate; on success return a WatchlistPayload with the inserted id; WHEN watchlists are listed, THE WATCHLIST STORE SHALL select every watchlists row ordered by id, giving a deterministic creation order, and map each to a WatchlistPayload(id, name, description); WHEN items are read for a watchlist id, THE WATCHLIST STORE SHALL return every matching row ordered by insertion (id) as item payloads; an unknown watchlist_id yields an empty list rather than an error, matching legacy's lack of an existence check before reads; WHEN an item is removed, THE WATCHLIST STORE SHALL delete EVERY row matching (watchlist_id, symbol.upper()) — there is no unique constraint so this can remove several duplicate rows at once — and RETURN whether any row was actually deleted, deviating from legacy's blind success report to match data.py's delete_position convention; WHEN existence is checked for a watchlist id, THE WATCHLIST STORE SHALL select watchlists.id for that id and return True only when a row exists, else False.

Derives from maverick.maverick.portfolio.watchlist.add-item, maverick.maverick.portfolio.watchlist.create-watchlist, maverick.maverick.portfolio.watchlist.list-watchlists, maverick.maverick.portfolio.watchlist.read-items, maverick.maverick.portfolio.watchlist.remove-item, maverick.maverick.portfolio.watchlist.watchlist-exists
