# Module maverick-mcp/maverick/backtesting/strategies/ml

<a id="bawan.backtest.ml-adaptive"></a>
### bawan.backtest.ml-adaptive — ML Adaptive

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.backtest.ml-adaptive.md
- citations:
- maverick-mcp/maverick/backtesting/strategies/ml/adaptive.py:111-139 (static) sha256:0e3e3e61449d534a63fbc5b0e2fdfefbc18884ccccb39f082440906e08e0ce66
- maverick-mcp/maverick/backtesting/strategies/ml/adaptive.py:141-164 (static) sha256:5034a7fbe123627f5621cdb876b8d515f135ab1cf1e9b15b33f0c0bd99b25830
- maverick-mcp/maverick/backtesting/strategies/ml/adaptive.py:180-206 (static) sha256:caa8cc75d6ea63676c13fa05415696d9a7289076646c93083ed8aa4ab5ff2d8c
- maverick-mcp/maverick/backtesting/strategies/ml/adaptive.py:92-109 (static) sha256:1ee5cde343f938c6406dc8f3a986a5d76083bec37880edf9a1900d678c5e6dfc
- maverick-mcp/maverick/backtesting/strategies/ml/adaptive.py:208-256 (static) sha256:b7adeafc992135749d4c5bc3863d11498c7560f193daff2d9ddb440977302643
- maverick-mcp/maverick/backtesting/strategies/ml/adaptive.py:271-276 (static) sha256:f7d9ef6c55cd8c05b183368c7ff6a2c6558842e2d7c2829c8d1a848b69aec1f7

WHEN a performance gradient is supplied, THE ADAPTIVE STRATEGY SHALL move each present adaptable parameter by gradient x learning rate x step size, clamped to the parameter's min/max bounds (defaulting to half/double the current value), and log each change; WHEN random-search adaptation runs, THE ADAPTIVE STRATEGY SHALL perturb each present adaptable parameter by a normal draw of scale |current| x 0.1, drawn from the seeded local rng when one was supplied (otherwise legacy global numpy state), clamped to min/max bounds, and keep the trial value for the next performance cycle to judge; WHEN recent performance is reported, THE ADAPTIVE STRATEGY SHALL adapt parameters by the configured method — gradient from the performance change when history exists, or random search — append the adapted parameters to history, and IF adaptation raises, THEN IT SHALL log the error without propagating it; THE ADAPTIVE STRATEGY SHALL score a return series with the annualized Sharpe ratio (mean/std x sqrt(252)), returning 0.0 for empty series or zero-variance returns so adaptation never divides by zero; WHEN signals are generated, THE ADAPTIVE STRATEGY SHALL produce the base strategy's entry/exit signals, track position returns over the lookback window, adapt parameters every adaptation_frequency steps and regenerate signals with the adapted parameters, and IF signal generation fails, THEN IT SHALL log the error and RETURN all-False signals; WHEN a reset is requested, THE ADAPTIVE STRATEGY SHALL restore the base strategy's parameters to a copy of the stored originals and clear the performance history, parameter history, and adaptation marker.

Derives from maverick.backtesting.strategies.ml.adaptive.adapt-parameters-gradient, maverick.backtesting.strategies.ml.adaptive.adapt-parameters-random-search, maverick.backtesting.strategies.ml.adaptive.adapt-parameters, maverick.backtesting.strategies.ml.adaptive.calculate-performance-metric, maverick.backtesting.strategies.ml.adaptive.generate-signals, maverick.backtesting.strategies.ml.adaptive.reset-to-original

<a id="bawan.backtest.ml-ensemble"></a>
### bawan.backtest.ml-ensemble — ML Ensemble

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.backtest.ml-ensemble.md
- citations:
- maverick-mcp/maverick/backtesting/strategies/ml/ensemble.py:71-103 (static) sha256:15d1c3e969cb7705977df404b51e66d698eea9e4309ba208dc11f3787541073b
- maverick-mcp/maverick/backtesting/strategies/ml/ensemble.py:105-132 (static) sha256:a3dc5edfcc93c7e53444186761f7134aff728d80cdcb3fd4eaefcbc67fa0eab2
- maverick-mcp/maverick/backtesting/strategies/ml/ensemble.py:164-231 (static) sha256:1c8271835a11931d638f4a1c0ab95d7259dd1643782a534d99573316195c75ce
- maverick-mcp/maverick/backtesting/strategies/ml/ensemble.py:244-315 (static) sha256:8670e6c0b4374bc9f8c42b5bd390a2893c4b77f14db046e2f0d1e0bd46eb0129
- maverick-mcp/maverick/backtesting/strategies/ml/ensemble.py:328-364 (static) sha256:d4b60aeba768ae78f0d22e616248a28b28cf3294d1909d8c205aadc5bafa961b
- maverick-mcp/maverick/backtesting/strategies/ml/ensemble.py:134-162 (static) sha256:d0de8b921a1460db4a7b0ccdba2bf1632be57a5a00eb0f8f37fdfdd93b8c168c
- maverick-mcp/maverick/backtesting/strategies/ml/ensemble.py:366-386 (static) sha256:833e97d63062fda8ea312200bd9e8b31175c790c648daef803a3a17cc883c39f

WHEN performance weights are requested, THE ENSEMBLE SHALL fall back to equal weights unless every strategy has at least lookback_period returns, then compute annualized Sharpes floored at zero and convert them to weights via exponential weighting that emphasizes better performers, falling back to equal weights when all Sharpes are zero; WHEN volatility weights are requested, THE ENSEMBLE SHALL fall back to equal weights unless every strategy has at least lookback_period returns, then annualize each strategy's volatility (floored at 0.01) and assign inverse-volatility weights normalized to sum to one; WHEN individual signals are collected, THE ENSEMBLE SHALL require each member's output to be boolean Series matching the data length, coercing non-bool dtypes to bool, and IF a member fails validation or raises, THEN IT SHALL substitute all-False fallback signals and log the failed strategy without aborting the ensemble; WHEN ensemble signals are generated, THE ENSEMBLE SHALL start each run from equal weights and empty history, return all-False signals for empty data, collect validated member signals, compute shift-lagged position returns, walk rebalance windows updating weights only from finite returns strictly before the boundary, combine via weighted voting over the per-bar weight history, and retain recent run-local returns for the performance summary; IF generation fails, THEN IT SHALL log the error and RETURN all-False signals; WHEN strategy performance is requested, THE ENSEMBLE SHALL report each member's total return, annualized return, volatility, Sharpe ratio, maximum drawdown, win rate, and current weight computed from its stored run-local returns, falling back to all-zero metrics for strategies without recorded returns; WHEN rebalance_frequency bars have elapsed since the last rebalance, THE ENSEMBLE SHALL recompute weights by the configured method (performance, volatility, or equal; unknown methods only log a warning) and record the rebalance point; IF weight updating raises, THEN IT SHALL log the error without propagating it; WHEN ensemble parameters are validated, THE ENSEMBLE SHALL return True only when it has at least one member strategy, the weighting method is performance, equal, or volatility, lookback and rebalance frequencies are positive, and every member strategy validates; otherwise it returns False.

Derives from maverick.backtesting.strategies.ml.ensemble.calculate-performance-weights, maverick.backtesting.strategies.ml.ensemble.calculate-volatility-weights, maverick.backtesting.strategies.ml.ensemble.generate-individual-signals, maverick.backtesting.strategies.ml.ensemble.generate-signals, maverick.backtesting.strategies.ml.ensemble.get-strategy-performance, maverick.backtesting.strategies.ml.ensemble.update-weights, maverick.backtesting.strategies.ml.ensemble.validate-parameters

<a id="bawan.backtest.ml-ensemble-voting"></a>
### bawan.backtest.ml-ensemble-voting — Combine member signals by weighted voting

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.backtest.ml-ensemble-voting.md
- citations:
- maverick-mcp/maverick/backtesting/strategies/ml/ensemble_voting.py:17-129 (static) sha256:aabb600cfa0d053e785a8da994e5ef7d98e98097ec876e6da5003fbd30276744

WHEN ensemble signals are combined, THE ENSEMBLE VOTING SHALL accumulate weight-qualified member entry/exit votes into normalized agreement fractions and emit a signal where agreement exceeds the method's threshold (weighted uses the configured entry/exit thresholds defaulting to 0.5; majority 0.5; supermajority 0.67; consensus 0.8), resolving simultaneous entry/exit conflicts by keeping the stronger vote and suppressing signals weaker than min_signal_strength, while returning all-False signals when no strategy carries a positive weight.

Derives from maverick.backtesting.strategies.ml.ensemble-voting.combine-weighted-signals

<a id="bawan.backtest.ml-feature-engineering"></a>
### bawan.backtest.ml-feature-engineering — ML Feature Engineering

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.backtest.ml-feature-engineering.md
- citations:
- maverick-mcp/maverick/backtesting/strategies/ml/feature_engineering.py:306-328 (static) sha256:4d29346eaaa357023021aaf543804d952161f375737f910de1ecffed8f05e9ee
- maverick-mcp/maverick/backtesting/strategies/ml/feature_engineering.py:330-422 (static) sha256:e1d91bae9d658a9c60a7eb7dda7d4332529ac06fdf05466175711c633a7bfa83
- maverick-mcp/maverick/backtesting/strategies/ml/feature_engineering.py:247-304 (static) sha256:d61e0adba01f79daef2dbd4464732402f19519b646aeb410f8d3664cba881ff1
- maverick-mcp/maverick/backtesting/strategies/ml/feature_engineering.py:51-106 (static) sha256:78603aab8924b92057b62ad55b287f55789259033a8f0516bc4f98f0a0845e74
- maverick-mcp/maverick/backtesting/strategies/ml/feature_engineering.py:198-245 (static) sha256:5e29741c0f2c894dc6bc30b75be068dfb01f51689bbe68516cb2381c889abfa2
- maverick-mcp/maverick/backtesting/strategies/ml/feature_engineering.py:108-196 (static) sha256:86d7b752283cb95e87bcc8e2347eb7f5d5f33e50cd888b9f7ce0893064092dfd

WHEN a target variable is requested, THE FEATURE EXTRACTOR SHALL classify each bar by the forward return over forward_periods bars (default 5): 2 (buy) when it exceeds the threshold (default 0.02), 0 (sell) when it falls below the negated threshold, and 1 (hold) otherwise; WHEN the full feature set is requested, THE FEATURE EXTRACTOR SHALL return an empty frame for None/empty input, concatenate the price, technical, statistical, and microstructure extracts each guarded individually so IF an extractor fails THEN THE SYSTEM SHALL log a warning and continue with the rest, and fall back to a minimal returns/close frame when nothing extracts successfully; results are forward-filled, zero-filled for warmup rows, and infinite values replaced with 0, while a critical error returns the minimal fallback instead of raising; WHEN microstructure features are extracted, THE FEATURE EXTRACTOR SHALL compute a high-low spread proxy over the mid price (default 0.02), Amihud illiquidity as absolute return over volume (0.0 without volume), a typical/weighted price, the overnight open gap versus the prior close, and close-to-high/close-to-low ratios, each falling back to neutral values when the required columns are missing; WHEN price features are extracted from OHLCV data, THE FEATURE EXTRACTOR SHALL compute high/low, close/open, spread, return, and log-return features with safe division and neutral fallbacks (ratio 1.0, spread 0.0) when columns are missing, and derive volume ratio, price-volume, and volume-return features from the 20-bar volume mean with zero/neutral fallbacks when volume is absent; WHEN statistical features are extracted, THE FEATURE EXTRACTOR SHALL compute per-lookback-period rolling short/long volatility and their ratio (safe-divided, neutral 1.0), rolling skewness and kurtosis of returns, rolling high/low close ratios (neutral 1.0 without high/low columns), and momentum and rate-of-change ratios, all on the close series; WHEN technical features are extracted, THE FEATURE EXTRACTOR SHALL compute SMA/EMA close ratios and SMA-EMA differences for every lookback period, RSI with 30/70 oversold/overbought flags (first rsi_period-1 rows forced NaN), MACD line/signal/histogram and a bullish flag, Bollinger band position and squeeze (zero-width guarded), a 14-period stochastic %K/%D that masks a zero price range with epsilon, and ATR with a close-relative ratio defaulting to 0.02, using neutral fallback values whenever the needed columns are missing.

Derives from maverick.backtesting.strategies.ml.feature-engineering.create-target-variable, maverick.backtesting.strategies.ml.feature-engineering.extract-all-features, maverick.backtesting.strategies.ml.feature-engineering.extract-microstructure-features, maverick.backtesting.strategies.ml.feature-engineering.extract-price-features, maverick.backtesting.strategies.ml.feature-engineering.extract-statistical-features, maverick.backtesting.strategies.ml.feature-engineering.extract-technical-features

<a id="bawan.backtest.ml-hybrid-adaptive"></a>
### bawan.backtest.ml-hybrid-adaptive — Combine adaptive and online-learning signals

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.backtest.ml-hybrid-adaptive.md
- citations:
- maverick-mcp/maverick/backtesting/strategies/ml/hybrid_adaptive.py:46-76 (static) sha256:b7a42ec0aff59eab239aac4a4ae04aafab5299922e39fd8cd3939c7439a81b6f

WHEN price data is supplied, THE HYBRID ADAPTIVE STRATEGY SHALL generate entry and exit signals from both the adaptive base strategy and its online-learning component, combine them with weights (base_weight = 1 - online_learning_weight, online weight applied to the online component), threshold the weighted sum at 0.5, and RETURN the combined boolean entry/exit signal Series.

Derives from maverick.backtesting.strategies.ml.hybrid-adaptive.generate-signals

<a id="bawan.backtest.ml-online-features"></a>
### bawan.backtest.ml-online-features — ML Online Features

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.backtest.ml-online-features.md
- citations:
- maverick-mcp/maverick/backtesting/strategies/ml/online_features.py:138-163 (static) sha256:181f6fca11cc6f79529e34df8c18e23a55a463b37d95fd332fce8fa18c8594cd
- maverick-mcp/maverick/backtesting/strategies/ml/online_features.py:23-136 (static) sha256:75bd3a85e7dee13e349bdd0a2c1bc6c4f5a78bb103e1f5cfba622c3d8070d7fd

WHEN a target is needed at index idx, THE ONLINE FEATURES MIXIN SHALL compute the forward close-to-close return over forward_periods and RETURN 2 (buy) if it exceeds +2%, 0 (sell) if it is below -2%, otherwise 1 (hold); IF fewer than forward_periods bars remain, THEN return 1 (hold) as the default; WHEN feature extraction is requested at a given end index, THE ONLINE FEATURES MIXIN SHALL build a fixed-length feature vector over the trailing feature_window (return statistics, price/SMA ratios, volatility ratio, and volume ratios with neutral defaults when data is insufficient), enforce consistency against the previously learned expected_feature_count, replace any non-finite values with defaults, and RETURN an empty array when data is too small, inconsistent, or extraction fails.

Derives from maverick.backtesting.strategies.ml.online-features.create-target, maverick.backtesting.strategies.ml.online-features.extract-features

<a id="bawan.backtest.ml-online-learning"></a>
### bawan.backtest.ml-online-learning — ML Online Learning

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.backtest.ml-online-learning.md
- citations:
- maverick-mcp/maverick/backtesting/strategies/ml/online_learning.py:243-316 (static) sha256:9fd665034f008f4588e94992807f56f8e245ba2ddc26f03e21944d0fc4ef7a2a
- maverick-mcp/maverick/backtesting/strategies/ml/online_learning.py:108-175 (static) sha256:ff2ceff043df8ad34e81034e7ee26c3b520717589820bcf38ecd52a304ad7ccd
- maverick-mcp/maverick/backtesting/strategies/ml/online_learning.py:76-94 (static) sha256:a655cf5dca486c271a10e603bb1802abaf2052b7a88bbd6f9506d25cd90924f1
- maverick-mcp/maverick/backtesting/strategies/ml/online_learning.py:177-241 (static) sha256:aec208c8b70f9f8afd5010eac87d5fe3ea02af30258c39d633c6052d86c13cc9

WHEN price data is supplied, THE ONLINE LEARNING STRATEGY SHALL walk the series from max(feature_window, initial_training_period + 10), updating the model as it goes, and SET entry signals where the prediction is buy (2) and exit signals where it is sell (0), but only when the prediction confidence meets confidence_threshold (using predict_proba, a sigmoid-style decision-function fallback, or a 0.6 default); IF the data is too short, THEN return all-False signal Series, and per-point prediction errors are skipped; WHEN the current index reaches the initial training period, THE ONLINE LEARNING STRATEGY SHALL collect feature/target examples over the trailing historical window (reserving the last 10 bars), fit a StandardScaler and the model only when at least min_training_samples exist and at least two classes are present, mark itself trained, and RETURN True; otherwise it returns False without training; WHEN the model type is sgd, THE ONLINE LEARNING STRATEGY SHALL create an SGDClassifier configured for incremental learning (log_loss, adaptive learning rate with eta0=0.01, random_state=42, warm_start=True, alpha=0.01) and leave the scaler unset until first fit; IF the model type is unsupported, THEN raise ValueError; WHEN new data arrives, THE ONLINE LEARNING STRATEGY SHALL perform initial batch training if not yet trained, otherwise apply an incremental partial_fit update every update_frequency bars over recent examples (skipping when fewer than 2 samples); IF a partial_fit fails, THEN reset the training flags so re-initialization can be attempted.

Derives from maverick.backtesting.strategies.ml.online-learning.generate-signals, maverick.backtesting.strategies.ml.online-learning.initial-training, maverick.backtesting.strategies.ml.online-learning.initialize-model, maverick.backtesting.strategies.ml.online-learning.update-model

<a id="bawan.backtest.ml-predictor"></a>
### bawan.backtest.ml-predictor — ML Predictor

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.backtest.ml-predictor.md
- citations:
- maverick-mcp/maverick/backtesting/strategies/ml/ml_predictor.py:46-60 (static) sha256:1d75e6965792b82fc9a7de57fa734318a4b37ea355003fd6e106003416d3e2fd
- maverick-mcp/maverick/backtesting/strategies/ml/ml_predictor.py:168-213 (static) sha256:6c285351ab1a7e28eb9ac87b987008cbc892a4eb82dd3b49b6c43d42149a7ab2
- maverick-mcp/maverick/backtesting/strategies/ml/ml_predictor.py:62-88 (static) sha256:76990c2b76a0dd447929ecca90c76194f87f0977e19b044610943f8e89f16a6e
- maverick-mcp/maverick/backtesting/strategies/ml/ml_predictor.py:90-153 (static) sha256:3c6cc5d6f0e227b69bce3847dbd76033a544003504af34d107c4a1f13033b4ec

WHEN the predictor is configured for the random_forest model type, THE ML PREDICTOR SHALL construct a RandomForestClassifier using n_estimators (default 100), max_depth (default 10), and random_state (default 42) from model_params plus any remaining parameters, and IF the model type is unsupported, THEN raise a ValueError; WHEN price data is supplied after training, THE ML PREDICTOR SHALL extract and fill missing features, scale them with the fitted scaler, and RETURN entry signals where the predicted class is 2 with probability above 0.6, and exit signals where the predicted class is 0 or class 1 with probability below 0.4; IF the model is not trained, THEN raise ValueError; WHEN OHLCV data is supplied, THE ML PREDICTOR SHALL extract features via its FeatureExtractor, build a classification target over target_periods ahead using return_threshold, drop rows where either features or target contain NaN, and RETURN the aligned (features, target) pair; WHEN training data is supplied, THE ML PREDICTOR SHALL prepare features and target, IF no valid training rows remain THEN raise ValueError, otherwise create and fit a scaled model, mark itself trained, and RETURN JSON-serializable metrics (train_accuracy, n_samples, n_features, target_distribution, and feature_importance when available); errors are logged and re-raised.

Derives from maverick.backtesting.strategies.ml.ml-predictor.create-model, maverick.backtesting.strategies.ml.ml-predictor.predict, maverick.backtesting.strategies.ml.ml-predictor.prepare-data, maverick.backtesting.strategies.ml.ml-predictor.train

<a id="bawan.backtest.ml-regime-aware"></a>
### bawan.backtest.ml-regime-aware — ML Regime Aware

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.backtest.ml-regime-aware.md
- citations:
- maverick-mcp/maverick/backtesting/strategies/ml/regime_aware.py:79-85 (static) sha256:109be50adf37b3f72079a34936d853f063cb0f5c171a859df7779115478fe5ee
- maverick-mcp/maverick/backtesting/strategies/ml/regime_aware.py:157-254 (static) sha256:0ed9de198d4028ee5486c63e8624dd5e3cf34263ae36c07064d3b20caf6dfaa4
- maverick-mcp/maverick/backtesting/strategies/ml/regime_aware.py:256-318 (static) sha256:2202113d47453ba2b5dbff2a7055299f5b8434f4de6d459a118db44f4a198ce8
- maverick-mcp/maverick/backtesting/strategies/ml/regime_aware.py:87-143 (static) sha256:9381381ebf14f620d408a6a2f7ebedde7604cbf769f16189b2afa38897a42b74
- maverick-mcp/maverick/backtesting/strategies/ml/regime_aware.py:320-340 (static) sha256:53e84acabbf97250154e5b483f11b92ae88b22104c6a6615755e5ffe9a33b9d5

WHEN historical price data is supplied, THE REGIME-AWARE STRATEGY SHALL fit its market regime detector to that data; WHEN price data is supplied, THE REGIME-AWARE STRATEGY SHALL fit only an unfitted detector (never refitting a pre-fitted one, to avoid train/test leakage), then walk the series updating the regime and regenerating signals from the active per-regime strategy whenever the regime or strategy changes; IF data is empty/too short or fitting fails, THEN it falls back to all-False signals or the first strategy's signals, and any error still yields valid all-False Series; WHEN regime analysis is requested, THE REGIME-AWARE STRATEGY SHALL RETURN a report of the current regime, total switches, per-regime counts, average regime durations, the last 50 history records, and the active strategy name; IF no regime history exists, THEN return an empty dictionary; WHEN updated at an index, THE REGIME-AWARE STRATEGY SHALL compute regime probabilities over the detector's lookback window and SWITCH to the most likely regime only when it differs from the current one, its probability meets switch_threshold, and the current regime has lasted at least min_regime_duration bars; it appends a regime history record and RETURNs whether a switch occurred; THE REGIME-AWARE STRATEGY SHALL consider its parameters valid only when at least one regime strategy is mapped, switch_threshold lies within [0, 1], min_regime_duration is non-negative, and every mapped strategy validates itself; otherwise it reports invalid.

Derives from maverick.backtesting.strategies.ml.regime-aware.fit-regime-detector, maverick.backtesting.strategies.ml.regime-aware.generate-signals, maverick.backtesting.strategies.ml.regime-aware.get-regime-analysis, maverick.backtesting.strategies.ml.regime-aware.update-current-regime, maverick.backtesting.strategies.ml.regime-aware.validate-parameters

<a id="bawan.backtest.ml-regime-detector"></a>
### bawan.backtest.ml-regime-detector — ML Regime Detector

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.backtest.ml-regime-detector.md
- citations:
- maverick-mcp/maverick/backtesting/strategies/ml/regime_detector.py:331-395 (static) sha256:5ab2473a37be2c5c53f7a25e51f1016b05689eba47b98e12fecd36d2b1a3b5d4
- maverick-mcp/maverick/backtesting/strategies/ml/regime_detector.py:131-164 (static) sha256:42be7b0c832aeb111b195e0638ea791c34f7847ff06e79c989a858a55fc5b0ee
- maverick-mcp/maverick/backtesting/strategies/ml/regime_detector.py:188-329 (static) sha256:5a64a0149726ff3f0fc592f45ebe99de747cb0634bba499e058ad0a0b53655ed
- maverick-mcp/maverick/backtesting/strategies/ml/regime_detector.py:416-462 (static) sha256:60ea8eca1113480f6aed1117b596c8a4951500e028472026186ce5ba0677f27c
- maverick-mcp/maverick/backtesting/strategies/ml/regime_detector.py:87-115 (static) sha256:0921192055f79474b580d3400993322fa3f128739c9a21a34e47267e59045a14

WHEN recent data is supplied, THE REGIME DETECTOR SHALL extract features, scale them with the fitted scaler, and RETURN the predicted regime label (0 bear, 1 sideways, 2 bull); IF the detector is unfitted, features are empty or mismatched, the prediction is out of range, or any error occurs, THEN fall back to the threshold classifier so a valid label is always returned; WHEN the rule-based classifier is requested, THE REGIME DETECTOR SHALL classify 2 (bull) when the normalized 20-day slope exceeds +0.001 and 20-day annualized volatility is below 0.25, 0 (bear) when the slope is below -0.001 and volatility exceeds 0.25, otherwise 1 (sideways); IF fewer than 20 bars are supplied, THEN return 1 (sideways); WHEN historical data is fitted, THE REGIME DETECTOR SHALL build overlapping-window features (skipping dimension-inconsistent or non-finite windows), clean NaN/inf, inject small noise into zero-variance features, scale them, and fit the GaussianMixture or KMeans after validating the fitted result; IF data or valid samples are insufficient or fitting fails for any reason, THEN fall back to the threshold method instead of raising; WHEN regime probabilities are requested, THE REGIME DETECTOR SHALL return the fitted model's real predict_proba output when available, or a one-hot vector of the predicted regime otherwise, and RETURN an honest one-hot fallback whenever no genuinely fitted probabilistic model is usable — never a fabricated uniform distribution; WHEN the detector is initialized, THE REGIME DETECTOR SHALL build a GaussianMixture (diagonal covariance, seeded, n_regimes components) for method 'hmm' or a KMeans (lloyd, seeded) for 'kmeans', or no model for 'threshold'; IF the method is unsupported, THEN raise ValueError.

Derives from maverick.backtesting.strategies.ml.regime-detector.detect-current-regime, maverick.backtesting.strategies.ml.regime-detector.detect-regime-threshold, maverick.backtesting.strategies.ml.regime-detector.fit-regimes, maverick.backtesting.strategies.ml.regime-detector.get-regime-probabilities, maverick.backtesting.strategies.ml.regime-detector.initialize-model

<a id="bawan.backtest.ml-regime-features"></a>
### bawan.backtest.ml-regime-features — Extract robust regime detection features

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.backtest.ml-regime-features.md
- citations:
- maverick-mcp/maverick/backtesting/strategies/ml/regime_features.py:18-178 (static) sha256:546c9c0bb240464d2c2c284c97da764a6111bc8ea94c67b5f223b7341f50be95

WHEN regime features are extracted from price data, THE FEATURE EXTRACTOR SHALL build a fixed-layout vector of return statistics (mean, std, skew, kurtosis over 5/10/20-bar windows), trend strength and momentum relative to the 20-bar SMA, volatility-regime and capped volatility-level measures, volume trend/surge indicators, and a high-low range regime, substituting neutral defaults wherever data is insufficient; IF the input is empty, too short, lacks a close column, or extraction fails, THEN return an empty array.

Derives from maverick.backtesting.strategies.ml.regime-features.extract-regime-features
