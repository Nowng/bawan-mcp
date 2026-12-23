# Module maverick-mcp/maverick/screening

<a id="bawan.screening.data"></a>
### bawan.screening.data — Screening Snapshots

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.screening.data.md
- citations:
- maverick-mcp/maverick/screening/data.py:206-258 (static) sha256:9da0e0d4c181206073de1f53b89c1b835a7345d19bbef98257a64305f65eeec4
- maverick-mcp/maverick/screening/data.py:175-203 (static) sha256:64ea8ca32dca6b635c5c1f60b6dd5dc1c8372d4f396e8788f3c73dce4d562390
- maverick-mcp/maverick/screening/data.py:139-172 (static) sha256:f25c42e20406ea53575676ddce8f3b9dda235a3add0069969423c13af535d7ad
- maverick-mcp/maverick/screening/data.py:88-136 (static) sha256:c5c3606121eb2f702a5588c0149ccbfc0547506a3c1e1d198eb33955b0185157

WHEN read_by_criteria is called, THE SCREENING DATA LAYER SHALL return up to limit rows from the latest bullish snapshot whose non-None criteria fields are all satisfied (AND-ed): minimum combined score, minimum momentum score (NULL momentum excluded), maximum price, and minimum volume checked against indicators["volume"] fail-closed — rows missing the volume indicator are excluded when min_volume is set — applying the filters in Python because the JSON indicator blob's query syntax is dialect-specific; WHEN read_latest_all is called, THE SCREENING DATA LAYER SHALL return the latest snapshot for each of the three screens independently — each from its own latest date_analyzed, score-descending, empty when a screen has no rows — with AllScreeningResults.date_analyzed left unset since one date cannot represent three independently-dated snapshots; WHEN read_top is called, THE SCREENING DATA LAYER SHALL return up to limit rows from the screen's latest date_analyzed ordered by combined_score descending, applying optional minimum combined-score and minimum momentum-score filters — where the momentum filter also excludes NULL momentum_score rows — and an empty list when the screen has no rows; WHEN replace_screen_snapshot is called for a screen and run date, THE SCREENING DATA LAYER SHALL delete all existing rows for that screen/date and insert the given rows fresh — idempotently, so repeated calls never grow the row count — and return the inserted count (0 for an empty list). The persisted date_analyzed is always the run date, not each row's own possibly-lagged bar date.

Derives from maverick.screening.data.read-by-criteria, maverick.screening.data.read-latest-all, maverick.screening.data.read-top, maverick.screening.data.replace-screen-snapshot

<a id="bawan.screening.screens"></a>
### bawan.screening.screens — Screening Rubrics

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.screening.screens.md
- citations:
- maverick-mcp/maverick/screening/screens.py:138-221 (static) sha256:07e4b01dc0d53044ab4d0371057a687cbe38bd26191b6cb02909298c1c02e189
- maverick-mcp/maverick/screening/screens.py:66-135 (static) sha256:acd5882707b38ecb7dcbe5705aaae442db976af49bd43243ddd62609c5b3e6ab
- maverick-mcp/maverick/screening/screens.py:224-300 (static) sha256:317ac7c15bd588d5a7c6fb3a8ab5c166d122cbbad886b25558ac8675b620bf73

WHEN score_bearish runs on a symbol's price history, THE BEARISH SCREEN SHALL return None unless the frame has at least settings.min_history_days bars, otherwise score +20 for close below SMA50, +20 for close below SMA200, +15 for RSI(14) below settings.rsi_oversold (else +10 for RSI below 40), +15 for MACD below its signal, +20 for a high-volume down day (volume above volume_decline_multiplier x 30-day average on a close-below-prior-close day), and +10 for ATR(14) below atr_contraction_multiplier x its 20-day average, returning a ScreeningResult only when combined_score reaches settings.bear_min_score; WHEN score_bullish runs on a symbol's price history, THE BULLISH SCREEN SHALL return None unless the frame has at least settings.min_history_days bars, otherwise score +25 each for close above SMA50/150/200, +25 for moving-average alignment (SMA50 > SMA150 > SMA200), +10 for volume above volume_surge_multiplier x its 30-day average, and +10 for RSI(14) below settings.rsi_overbought, returning a ScreeningResult only when combined_score reaches settings.bullish_min_score (legacy's separate +15 uptrend-pattern heuristic is folded into the MA-alignment criterion); WHEN score_supply_demand runs on a symbol's price history, THE SUPPLY_DEMAND SCREEN SHALL return None unless the frame has at least settings.min_history_days bars AND all seven gate conditions hold (close above SMA150 and SMA200, SMA150 above SMA200, SMA200 rising over 22 bars, SMA50 above SMA150 and SMA200, close above SMA50), otherwise returning a result whose combined_score is the 50-point-base breakout strength (+25 for volume above 1.2x its 30-day average, +25 for close within 25% of the 252-bar high) and whose momentum_score is the close-vs-SMA200 distance scaled by 5 and clipped to [0, 100].

Derives from maverick.screening.screens.score-bearish, maverick.screening.screens.score-bullish, maverick.screening.screens.score-supply-demand

<a id="bawan.screening.service"></a>
### bawan.screening.service — Screening Service

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.screening.service.md
- citations:
- maverick-mcp/maverick/screening/service.py:185-215 (static) sha256:5c09b306db2c2ca46c975b74618de387bffab36991a196dda7ce7e17e0c334c7
- maverick-mcp/maverick/screening/service.py:162-169 (static) sha256:4d97c1b6aacb1bded04fe2e74c09d4f05b8756bb8fd8de22c98513283c8df1e7
- maverick-mcp/maverick/screening/service.py:131-143 (static) sha256:e0f1fed481fdc30858badee3636548239e91cebdc39eca13d834d6911be57312
- maverick-mcp/maverick/screening/service.py:117-129 (static) sha256:d568d7659f0d67c806bf5a1fdce2bc0dbc4355fd385552f06c2f6ffd9f8517c1
- maverick-mcp/maverick/screening/service.py:171-181 (static) sha256:3b502bbe433ded9e12440e14e6e9df3e458a10cffb5313f43894d5d5cba3b4b4
- maverick-mcp/maverick/screening/service.py:145-160 (static) sha256:21940c2ca677c963c657c96a72dff23913b70fdcad3a73827fc2977120da54bb
- maverick-mcp/maverick/screening/service.py:255-282 (static) sha256:16b2605e3c917eb952de43fad02a6a07cc1e0193dd2452c833c7c5c881f89524
- maverick-mcp/maverick/screening/service.py:290-291 (static) sha256:b32bdfa34b5703eafd7163f04ba249539024f6e4261887585cfadaa3850a19bd
- maverick-mcp/maverick/screening/service.py:284-288 (static) sha256:9304e0682d25c3adc08ff8462672c4996a0009d821c8ff2324d62bcfa58b8919
- maverick-mcp/maverick/screening/service.py:217-253 (static) sha256:9f62d1314bf872e3d6405454ab6a5b7d0a5eaad8a01a3dbc174d99767221220c

WHEN a sweep needs price history, THE SCREENING SERVICE SHALL fetch each symbol's history exactly once over a trailing 400-calendar-day window with at most 4 concurrent fetches, keep the frames whose fetch succeeded, log a warning and count as failed every symbol whose fetch raised, and return the frames plus the failure count; WHEN get_all is called, THE SCREENING SERVICE SHALL ensure the schema exists and return the independently-dated latest snapshot of each screen via data.read_latest_all in a read-only session; WHEN get_bearish is called, THE SCREENING SERVICE SHALL ensure the schema exists, clamp the limit, and return up to that many rows from the latest bearish snapshot via data.read_top in a read-only session, applying the optional minimum combined-score filter; WHEN get_bullish is called, THE SCREENING SERVICE SHALL ensure the schema exists, clamp the limit, and return up to that many rows from the latest bullish snapshot via data.read_top in a read-only session, applying the optional minimum combined-score filter; WHEN get_by_criteria is called, THE SCREENING SERVICE SHALL ensure the schema exists, clamp the limit, and return up to that many rows from the latest bullish snapshot matching the given ScreeningCriteria via data.read_by_criteria in a read-only session; WHEN get_supply_demand is called, THE SCREENING SERVICE SHALL ensure the schema exists, clamp the limit, and return up to that many rows from the latest supply_demand snapshot via data.read_top in a read-only session, applying the optional minimum momentum-score filter; IF a sweep fetched zero symbols successfully, THEN THE SCREENING SERVICE SHALL skip the destructive replace_screen_snapshot call and log a warning preserving whatever snapshot was already persisted — writing zero rows for today would otherwise wipe a prior good snapshot dated today; WHEN run_all_screens is called, THE SCREENING SERVICE SHALL run one sweep over bullish, bearish, and supply_demand sharing a single universe fetch, returning a dict of ScreenRun keyed by screen; WHEN run_screen is called, THE SCREENING SERVICE SHALL raise ValueError for an unknown screen name, otherwise run a single-screen sweep and return that screen's ScreenRun; WHEN _run_sweep is called for a tuple of screens, THE SCREENING SERVICE SHALL ensure the schema, resolve the universe (capped at settings.universe_max), fetch every symbol's history once, score each requested rubric against every frame off the event loop, persist each screen's snapshot through _persist_if_safe against the same successful-fetch count, and return per-screen ScreenRun counts (screened, qualified, failed, date, duration) sharing one sweep start time.

Derives from maverick.screening.service.fetch-universe, maverick.screening.service.get-all, maverick.screening.service.get-bearish, maverick.screening.service.get-bullish, maverick.screening.service.get-by-criteria, maverick.screening.service.get-supply-demand, maverick.screening.service.persist-if-safe, maverick.screening.service.run-all-screens, maverick.screening.service.run-screen, maverick.screening.service.run-sweep

<a id="bawan.screening.tools"></a>
### bawan.screening.tools — Screening Tools

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.screening.tools.md
- citations:
- maverick-mcp/maverick/screening/tools.py:90-99 (static) sha256:21c6faf9872e9de919989ffb2a9d33299c1d268ce8623bafa1e9749c80eb9da3
- maverick-mcp/maverick/screening/tools.py:66-75 (static) sha256:c031109cfaa9c80b655740e92949c26bfc84bc5d5043249b541a925079b992f4
- maverick-mcp/maverick/screening/tools.py:54-63 (static) sha256:18b266db11874b7347ce53cc2d0bc6007526de7b348daaffe7f3380906c33bec
- maverick-mcp/maverick/screening/tools.py:102-121 (static) sha256:fc627480905769d39e2a742a31835f07bf82df499eba9330680cd8d76caef4af
- maverick-mcp/maverick/screening/tools.py:78-87 (static) sha256:45b8871a477e259159a4f030a0b8476957a4c4b8ff64f6fb0ab1ead9b74726cb
- maverick-mcp/maverick/screening/tools.py:162-169 (static) sha256:915ec002ff4ad717828cd3fbbf734d23e6b6644ad2dba79217ae9881b938ca4d
- maverick-mcp/maverick/screening/tools.py:124-150 (static) sha256:969e7ddf0c17f118718db6ab20228e3babba72801b61353b9cee596156497a13

WHEN screening_get_all is called, THE SCREENING TOOL SHALL delegate to service.get_all, dump the model, add "status": "success", and return it — the latest snapshot of each screen, each independently dated; any exception becomes {"status": "error", "error": str(exc)}; WHEN screening_get_bearish is called, THE SCREENING TOOL SHALL delegate to service.get_bearish with limit (default 20) and optional min_score, returning the success results payload; any exception becomes {"status": "error", "error": str(exc)}; WHEN screening_get_bullish is called, THE SCREENING TOOL SHALL delegate to service.get_bullish with limit (default 20) and optional min_score, returning the success results payload; any exception becomes {"status": "error", "error": str(exc)}; WHEN screening_get_by_criteria is called, THE SCREENING TOOL SHALL build a ScreeningCriteria from the optional min_momentum_score, min_volume, max_price, and min_combined_score arguments (AND-ed), delegate to service.get_by_criteria with limit (default 20), and return the success results payload; any exception becomes {"status": "error", "error": str(exc)}; WHEN screening_get_supply_demand is called, THE SCREENING TOOL SHALL delegate to service.get_supply_demand with limit (default 20) and optional min_momentum_score, returning the success results payload; any exception becomes {"status": "error", "error": str(exc)}; WHEN register is called, THE SCREENING TOOL LAYER SHALL register the five read-only getters with read_only_hint annotations and screening_run_screens with read_only_hint False, destructive_hint False, idempotent_hint True; WHEN screening_run_screens is called, THE SCREENING TOOL SHALL recompute the named screen (validity checked at runtime by service.run_screen's ValueError) or all three when screen is omitted, always returning a screen-name -> ScreenRun mapping so callers never branch on shape. WHEN every run screened zero symbols, THE SCREENING TOOL SHALL return the error payload explaining the local universe is empty and pointing to the price-history fetch tools. Other exceptions become {"status": "error", "error": str(exc)}.

Derives from maverick.screening.tools.get-all, maverick.screening.tools.get-bearish, maverick.screening.tools.get-bullish, maverick.screening.tools.get-by-criteria, maverick.screening.tools.get-supply-demand, maverick.screening.tools.register, maverick.screening.tools.run-screens
