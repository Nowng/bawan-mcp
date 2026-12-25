---
id: bawan.backtest.service-support
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Backtest Service Support
sources:
  - path: bawan-mcp/bawan/backtest/service_support.py
    startLine: 163
    endLine: 186
    digest: sha256:5bf918f7b407a9230504584b333578e33d05a512cea10b5a5cceb6790ecc4c02
    certainty: static
  - path: bawan-mcp/bawan/backtest/service_support.py
    startLine: 194
    endLine: 210
    digest: sha256:9874da7affa5044c7e94d10744038d0c4526ca3a42486edaa0ae5b3de3b36495
    certainty: static
  - path: bawan-mcp/bawan/backtest/service_support.py
    startLine: 63
    endLine: 75
    digest: sha256:f1f9c44920ec2e86f7e405c030508e539626d6e07a5d1637155535776baf0f7a
    certainty: static
  - path: bawan-mcp/bawan/backtest/service_support.py
    startLine: 122
    endLine: 134
    digest: sha256:85e61848682989128f81c6b3aabe2537c4c31d3261b6c59c43d78f141add799a
    certainty: static
  - path: bawan-mcp/bawan/backtest/service_support.py
    startLine: 109
    endLine: 119
    digest: sha256:123607d6d41882a93ed06e4f1c1b744e6d4a0a2de18f8b65383cd4f59c84ba61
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

WHEN a batch of per-item backtests runs, THE BACKTESTING SERVICE SHALL execute them under a shared semaphore limited to BATCH_CONCURRENCY (6, matching legacy parallelism) and RETURN successes and failures as separate lists in input order, so one item's error never cancels the others; WHEN a walk-forward summary is requested, THE BACKTESTING SERVICE SHALL compose text stating average return, Sharpe ratio, and profitable-period consistency, and append a robustness verdict: robust when Sharpe >= 1.0 and consistency >= 0.7, moderate when Sharpe >= 0.5 and consistency >= 0.5, otherwise a warning that the strategy may not be robust; WHEN a TemplateStrategy is built for an ensemble base, THE BACKTESTING SERVICE SHALL require the strategy type to exist in STRATEGY_TEMPLATES and default its parameters to the template's own defaults; IF the type is unknown, THEN IT SHALL raise a ValueError naming the offending strategy and listing the available ones; WHEN parameters are resolved for a strategy, THE BACKTESTING SERVICE SHALL start from that strategy template's default parameters (or an empty base for an unknown strategy) and override every key whose supplied value is not None, reproducing legacy's two-branch parameter resolution; WHEN a backtesting tool call omits dates, THE BACKTESTING SERVICE SHALL default the end date to today and the start date to end minus the tool's own default_days lookback, honoring any supplied ISO start/end dates as-is.

Derives from maverick.backtesting.service-support.gather-bounded, maverick.backtesting.service-support.generate-wf-summary, maverick.backtesting.service-support.init-2, maverick.backtesting.service-support.merge-parameters, maverick.backtesting.service-support.resolve-dates