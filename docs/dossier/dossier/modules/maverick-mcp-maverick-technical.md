# Module maverick-mcp/maverick/technical

<a id="bawan.technical.analysis"></a>
### bawan.technical.analysis — Technical Analysis

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.technical.analysis.md
- citations:
- maverick-mcp/maverick/technical/analysis.py:201-259 (static) sha256:bc380b80a1eaa5c52bace0938be4bcd13ceded3f68d40a693a49274b5a671fb5
- maverick-mcp/maverick/technical/analysis.py:107-152 (static) sha256:c54d0e3cee0473a7dd33c43447fa8cb4b60c42df2f02aa4982c472be2d3d9ea2
- maverick-mcp/maverick/technical/analysis.py:76-104 (static) sha256:68688f3f190a99c26b73d017221c48836b8c94aa0d5b2ee085319a00c63b261c
- maverick-mcp/maverick/technical/analysis.py:155-198 (static) sha256:0ce1277a2d93622c71bb44d5d34dbd4fb9829aa9417f7fc18f49709302a338de
- maverick-mcp/maverick/technical/analysis.py:328-369 (static) sha256:cba9a4009dbded109cc5aa6732eeed75c9e8e2186d5ef48674f69a2bd94f2c31
- maverick-mcp/maverick/technical/analysis.py:262-315 (static) sha256:c7e597a9b011b01b88724673ec4186e06f7ac126acbe7bdd861753e8193675b0
- maverick-mcp/maverick/technical/analysis.py:394-454 (static) sha256:5b9bd91555fcba89601dc2c10e49a32972dc1fd90221e84019e3aab277c05096
- maverick-mcp/maverick/technical/analysis.py:372-391 (static) sha256:f710e0a6a14cd51a56320a8b9c9bcdafea6d1c32bf9bb899b1ed7092cdb98c1b

WHEN a prepared frame carries Bollinger Band values, THE BOLLINGER RUBRIC SHALL label the price position relative to the bands (above upper as overbought, below lower as oversold, above middle as bullish, below middle as bearish) and SHALL read band width over five bars as contracting (potential breakout), expanding, or stable, returning a BollingerAnalysis or an 'unavailable' position when data is missing; WHEN a prepared frame carries MACD values, THE MACD RUBRIC SHALL label the indicator bullish, bearish, improving, weakening, or neutral from the MACD-vs-signal-line position and histogram sign, and SHALL report a bullish or bearish crossover when at least two rows of history show the lines crossing, returning a MACDAnalysis with rounded values or an 'unavailable' indicator when data is missing; WHEN a prepared frame carries RSI values, THE RSI RUBRIC SHALL label the current reading overbought above the configured threshold, oversold below the configured threshold, otherwise bullish above 50 and bearish at or below it, returning an RSIAnalysis with the rounded value, period, signal, and description, or an 'unavailable' signal when the data is missing; WHEN a prepared frame carries stochastic values, THE STOCHASTIC RUBRIC SHALL label %K/%D overbought or oversold when both readings exceed or fall below the configured thresholds, otherwise bullish or bearish by their relative position, and SHALL report a crossover when at least two rows of history show %K crossing %D, returning a StochasticAnalysis or an 'unavailable' signal when data is missing; WHEN a prepared frame carries trend inputs, THE TREND RUBRIC SHALL add one point each for close above the short SMA, close above the EMA, EMA above the short SMA, short SMA above the long SMA, RSI above 50, MACD above zero, and ADX above the configured trend threshold, each check contributing only when both operands are present, then bucket the 0-7 score into a direction and return a TrendAnalysis; a missing-data score of 0 deliberately reads as bearish; WHEN a prepared frame carries volume, THE VOLUME RUBRIC SHALL compare the current bar's volume against a 10-bar trailing average (or the whole frame's average when fewer than 10 bars exist) and SHALL label above-average volume as bullish or bearish by the last close's direction, below-average volume as weak conviction, and the middle band as neutral, returning a VolumeAnalysis with the ratio or an 'unavailable' signal when data is missing or the average is zero; WHEN trend, RSI, MACD, and stochastic analyses are supplied, THE OUTLOOK RUBRIC SHALL count weighted bullish and bearish signals — a trend score of 5 or more counts 2 bullish, 2 or fewer counts 2 bearish, and RSI, MACD (signal or crossover), and stochastic each contribute 1 — then return 'strongly bullish' or 'strongly bearish' at four or more signals, 'moderately' on a plain majority, and 'neutral' otherwise; WHEN a prepared frame carries High, Low, and Close columns, THE LEVELS RUBRIC SHALL take the observed minimum low and maximum high over the configured lookback window and return them as the single support and resistance levels with the bar count, raising ValueError when the window contains NaN or non-finite prices and returning empty levels for an empty frame or missing columns.

Derives from maverick.technical.analysis.analyze-bollinger, maverick.technical.analysis.analyze-macd, maverick.technical.analysis.analyze-rsi, maverick.technical.analysis.analyze-stochastic, maverick.technical.analysis.analyze-trend, maverick.technical.analysis.analyze-volume, maverick.technical.analysis.generate-outlook, maverick.technical.analysis.support-resistance

<a id="bawan.technical.config"></a>
### bawan.technical.config — Technical Config

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.technical.config.md
- citations:
- maverick-mcp/maverick/technical/config.py:47-49 (static) sha256:66c7181ffa5e6bd4962c4014934abe126e545de1b67f599b7f2aa61528de36a5
- maverick-mcp/maverick/technical/config.py:52-54 (static) sha256:4d494b6e6143beee133859d1d22e4ccc60a6a2dff1b16f033fd63dfd1adcc1e7

WHEN technical settings are requested, THE CONFIGURATION ACCESSOR SHALL return the process-wide cached TechnicalSettings singleton, constructing it from environment variables on first access via an lru_cache of size one; WHEN a test needs fresh technical settings, THE CONFIGURATION ACCESSOR SHALL clear the cached TechnicalSettings singleton so that the next access rebuilds it from the current environment.

Derives from maverick.technical.config.get-technical-settings, maverick.technical.config.reset-technical-settings

<a id="bawan.technical.indicators-ext"></a>
### bawan.technical.indicators-ext — Extended Technical Indicators

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.technical.indicators-ext.md
- citations:
- maverick-mcp/maverick/technical/indicators.py:160-198 (static) sha256:2751d531fa0a0a8eb6e3171e522e3fe4474d0b28865a7115f415aef8285e85ad
- maverick-mcp/maverick/technical/indicators.py:92-110 (static) sha256:603ea00b624e365c9b61ffa3b5358689d1a6cadbcade7498fc87d80f4e19765f
- maverick-mcp/maverick/technical/indicators.py:113-128 (static) sha256:436e4e533f43650a6e0088f3f772efa6005847516e7b8d3de54464e3f8e1622c
- maverick-mcp/maverick/technical/indicators.py:29-42 (static) sha256:36ae9173b72eff9993161a15cda098900203e1e2806c21a5bb4f985094adc801
- maverick-mcp/maverick/technical/indicators.py:66-89 (static) sha256:a54791351701a24b6f350138e1e8b4443df6d1cc846265436101e7782e638199
- maverick-mcp/maverick/technical/indicators.py:45-63 (static) sha256:09f65575e300bc1ca6ea6050aa075195ee1ceeff57d7739dcaeeb797063a9009
- maverick-mcp/maverick/technical/indicators.py:23-26 (static) sha256:1adf55a2befde59fb7906ea38a43337a0fb61c98caefc1499cd7918c3625a293
- maverick-mcp/maverick/technical/indicators.py:131-157 (static) sha256:b631d749689f43ae193eca45df6ee1f9a634bae8f4277c5256ac235bcc58e835

WHEN high, low, and close series are supplied, THE ADX INDICATOR SHALL compute Wilder-smoothed +DM and -DM scaled by 100 over this module's own presma-seeded ATR to form +DI and -DI, then the Wilder-smoothed DX of 100 times the absolute +DI/-DI difference over their sum, returning an all-NaN series when history is shorter than length+1; the ATR reuse deliberately matches the TA-Lib-free pandas-ta golden recorded for this indicator; WHEN high, low, and close series are supplied, THE ATR INDICATOR SHALL compute the true range as the maximum of high-minus-low, high-minus-prior-close, and low-minus-prior-close magnitudes (high-low on the first row), seed the Wilder recursion with the mean of the first period true ranges, and return the ewm(alpha=1/period) smoothed result; IF the series is shorter than the period THEN IT SHALL return an all-NaN series; WHEN a close series is supplied with a length and std multiple, THE BOLLINGER INDICATOR SHALL return a DataFrame with mid (the length-period rolling mean), upper, and lower (mid plus/minus std times the rolling sample standard deviation with ddof=1), matching pandas-ta's bbands default; WHEN a close series and a period are supplied, THE EMA INDICATOR SHALL seed the first period-1 rows as NaN, set the period-th row to the simple average of the first period closes, and run the ewm(span=period, adjust=False) recursion from there; IF the series is shorter than the period THEN THE EMA INDICATOR SHALL return an all-NaN series; WHEN a close series is supplied with fast, slow, and signal periods, THE MACD INDICATOR SHALL swap the fast and slow periods when inverted, compute the macd line as the fast EMA minus the slow EMA built from this module's own seeded ema, the signal line as an EMA of the macd line starting at its first valid value, and the histogram as macd minus signal, returning a DataFrame with columns macd, signal, and histogram; WHEN a close series is supplied, THE RSI INDICATOR SHALL compute the relative strength index with Wilder smoothing (ewm alpha 1/period) on the gain and loss series; IF the average gain and average loss are both zero THEN THE RSI INDICATOR SHALL report 50.0 as the neutral reading instead of a 0/0 NaN; IF the series is shorter than the period THEN IT SHALL return an all-NaN series; WHEN a close series and a period are supplied, THE SMA INDICATOR SHALL return the simple moving average as a rolling mean with min_periods equal to the period, yielding NaN for the first period-1 rows, matching pandas-ta's non-TA-Lib formula; WHEN high, low, and close series are supplied, THE STOCHASTIC INDICATOR SHALL compute %K as the close's position within the k-period high/low range smoothed by smooth_k, and %D as a d-period SMA of %K, returning a DataFrame with columns k and d; IF the k-period range is ever exactly zero THEN IT SHALL add a machine-epsilon offset to the entire range series, mirroring pandas-ta's non_zero_range helper.

Derives from maverick.technical.indicators.adx, maverick.technical.indicators.atr, maverick.technical.indicators.bollinger, maverick.technical.indicators.ema, maverick.technical.indicators.macd, maverick.technical.indicators.rsi, maverick.technical.indicators.sma, maverick.technical.indicators.stochastic

<a id="bawan.technical.service"></a>
### bawan.technical.service — Technical Analysis Service

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.technical.service.md
- citations:
- maverick-mcp/maverick/technical/service.py:242-268 (static) sha256:4c4a4d69c5da4a179a73481ef0f18157a43ff0c0b7eefa8853b86ef288b7cba2
- maverick-mcp/maverick/technical/service.py:329-364 (static) sha256:8d2bb4d4573af645132917363f2645ebbaf9955b18e112294ea2b7166301aef9
- maverick-mcp/maverick/technical/service.py:216-240 (static) sha256:6f7491a80abdb9c275f7678c2b8347ecd4147bb28c26e7b48e06b53cd4db8db1
- maverick-mcp/maverick/technical/service.py:202-214 (static) sha256:9757ecd58f5dcedf00a100f7a9e8e278c7ca5155f74346a9ecaf71fedbcc983b
- maverick-mcp/maverick/technical/service.py:270-294 (static) sha256:13655920dd2b50039391941d7dc9cb12080db7718c7d0fded535d814e9baa131
- maverick-mcp/maverick/technical/service.py:306-315 (static) sha256:d95dae8f73c837ad7b74bc5a3eed37e80c9f7e3b7f20b3b39350b5ba5f9d455c
- maverick-mcp/maverick/technical/service.py:296-304 (static) sha256:acbd563923b90e222a27f81c7656f2b27803b3a6b8143f634aa1a2751dbdcd2b
- maverick-mcp/maverick/technical/service.py:317-325 (static) sha256:4728f353785359bbe0a65ffc5f534aa91a432ed966b8e746b1ae75ea50914203

WHEN a Bollinger analysis is requested, THE TECHNICAL SERVICE SHALL apply optional period and std overrides to the settings, fetch the prepared frame under the analysis timeout, guard the Close and the three band columns (bb_mid, bb_upper, bb_lower), and return the BollingerAnalysis; WHEN a full technical analysis is requested, THE TECHNICAL SERVICE SHALL fetch the prepared frame under the analysis timeout, guard the Close and sma_long columns (which also guarantees Close is real before the non-optional current_price field is built), run every rubric (trend, RSI, MACD, stochastic, Bollinger, volume, levels, outlook), and return a FullTechnicalAnalysis carrying the upper-cased ticker, the rounded latest close, and analysis metadata; WHEN a MACD analysis is requested, THE TECHNICAL SERVICE SHALL apply optional fast, slow, and signal period overrides to the settings, fetch the prepared frame under the analysis timeout, guard the Close, macd, macd_signal, and macd_hist columns, and return the MACDAnalysis; WHEN an RSI analysis is requested for a ticker, THE TECHNICAL SERVICE SHALL apply the optional period override to the settings, fetch the indicator-prepared frame under the analysis timeout, guard the Close and rsi columns, and return the RSIAnalysis produced by the pure rubric; WHEN a stochastic analysis is requested, THE TECHNICAL SERVICE SHALL apply optional k, d, and smooth-k period overrides to the settings, fetch the prepared frame under the analysis timeout, guard the Close and the stoch_k and stoch_d columns, and return the StochasticAnalysis; WHEN support and resistance levels are requested, THE TECHNICAL SERVICE SHALL fetch the prepared frame under the analysis timeout and return the observed range levels computed over the caller's requested day range; WHEN a trend analysis is requested, THE TECHNICAL SERVICE SHALL fetch the prepared frame under the analysis timeout, guard the Close and sma_long columns so a resting 0 score built from missing data is never returned as if it were a real bearish reading, and return the TrendAnalysis; WHEN a volume analysis is requested, THE TECHNICAL SERVICE SHALL fetch the prepared frame under the analysis timeout, guard the Close and Volume columns, and return the VolumeAnalysis.

Derives from maverick.technical.service.get-bollinger, maverick.technical.service.get-full-analysis, maverick.technical.service.get-macd, maverick.technical.service.get-rsi, maverick.technical.service.get-stochastic, maverick.technical.service.get-support-resistance, maverick.technical.service.get-trend, maverick.technical.service.get-volume

<a id="bawan.technical.tool-surface"></a>
### bawan.technical.tool-surface — Technical Tool Surface

- type: requirement
- ears: event
- status: confirmed
- nature: presentation
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.technical.tool-surface.md
- citations:
- maverick-mcp/maverick/technical/tools.py:14-22 (static) sha256:a7dc1803eb685f33d3f4e3d7384a9f222007b902c12186426a680cfdd90c4ecd
- maverick-mcp/maverick/technical/tools.py:96-111 (static) sha256:b77a9447c23ed6677a863a4c76ef57492521b5a1a42faef697439677dbd434ac
- maverick-mcp/maverick/technical/tools.py:49-74 (static) sha256:82841674435714f09d434781d9cedbaefb2d32fabbf0d7221c8153c7991f3095
- maverick-mcp/maverick/technical/tools.py:122-125 (static) sha256:35586b2f3fc42a4933ca1868def05553804a8b6c100d55bfbebbc5ec5fedbaaa
- maverick-mcp/maverick/technical/tools.py:31-46 (static) sha256:5ab1d1b2d9bed7352d75a165fc5f8f45290286f94009f45e0395a52a6af31067
- maverick-mcp/maverick/technical/tools.py:77-93 (static) sha256:1edb1cf9186fb198733d18dd70ca880a2704f61c1dc806f1010fb0dce742a87d

WHEN the server assembly supplies a TechnicalService, THE TECHNICAL TOOLS MODULE SHALL store it in the module-level seam that every tool function calls through, keeping the tool functions themselves free of any service-construction concerns; WHEN the technical_get_full_technical_analysis tool is called, THE TECHNICAL SERVICE SHALL run get_full_analysis for the requested calendar days (levels default to 30 trailing bars; indicators fetch additional warm-up history) and return the full dumped analysis with status success; on any exception IT SHALL return an error status dict; WHEN the technical_get_macd_analysis tool is called, THE TECHNICAL SERVICE SHALL run get_macd with optional fast, slow, and signal period overrides (None falling back to TechnicalSettings defaults) and return the dumped analysis with an upper-cased ticker and status success; on any exception IT SHALL return an error status dict carrying the exception message; WHEN register is called with a FastMCP instance, THE TECHNICAL TOOLS MODULE SHALL register all four technical tools under their own function names, each carrying the honest read-only annotation; WHEN the technical_get_rsi_analysis tool is called, THE TECHNICAL SERVICE SHALL run the configured service's get_rsi with optional period and days overrides and return the dumped analysis with an upper-cased ticker and status success; on any exception IT SHALL return an error status dict carrying the exception message instead of raising; WHEN the technical_get_support_resistance tool is called, THE TECHNICAL SERVICE SHALL run get_support_resistance for the requested calendar days (None uses the sr_lookback default of 30 bars) and return the observed low/high range with method and bar count — without synthetic price levels — plus an upper-cased ticker and status success; on any exception IT SHALL return an error status dict.

Derives from maverick.technical.tools.configure, maverick.technical.tools.full-technical-analysis, maverick.technical.tools.macd-analysis, maverick.technical.tools.register, maverick.technical.tools.rsi-analysis, maverick.technical.tools.support-resistance
