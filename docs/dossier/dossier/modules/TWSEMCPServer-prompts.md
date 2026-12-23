# Module TWSEMCPServer/prompts

<a id="bawan.prompts.dividend-strategy"></a>
### bawan.prompts.dividend-strategy — Dividend investment strategy prompt template

- type: requirement
- ears: event
- status: confirmed
- nature: presentation
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.prompts.dividend-strategy.md
- citations:
- TWSEMCPServer/prompts/dividend_investment_strategy_prompt.py:4-126 (static) sha256:c445228516dd27aeca830b09b112a43a33ab2d345128254639b4e97e4f4edd20

WHEN a user requests a dividend investment strategy, THE PROMPT TEMPLATE SHALL return Chinese guidance for strategy types high_yield, growth, timing, and sector across a quarterly or annual horizon, mapping each to a prescribed TWSE tool flow and forbidding template numbers from being treated as real data.

Derives from twsemcp.prompts.dividend-investment-strategy-prompt.dividend-investment-strategy

<a id="bawan.prompts.foreign-investment-analysis"></a>
### bawan.prompts.foreign-investment-analysis — Foreign investment analysis prompt template

- type: requirement
- ears: event
- status: confirmed
- nature: presentation
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.prompts.foreign-investment-analysis.md
- citations:
- TWSEMCPServer/prompts/foreign_investment_analysis_prompt.py:4-75 (static) sha256:7140da4a5b442a494930e4561987c08e77cf74e1de6955104f1a43ec036d4779

WHEN a user requests foreign investment analysis, THE PROMPT TEMPLATE SHALL return Chinese guidance for industry, top-holdings, or single-stock analysis, directing the agent to call the matching TWSE foreign-holdings tools and to base every conclusion only on actual tool returns.

Derives from twsemcp.prompts.foreign-investment-analysis-prompt.foreign-investment-analysis

<a id="bawan.prompts.fundamental-healthcheck"></a>
### bawan.prompts.fundamental-healthcheck — Fundamental health check prompt template

- type: requirement
- ears: event
- status: confirmed
- nature: presentation
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.prompts.fundamental-healthcheck.md
- citations:
- TWSEMCPServer/prompts/company_fundamental_healthcheck_prompt.py:4-101 (static) sha256:911399e0db4b84bc69a5df3fc4181e0655d7a6d7fc3bb979fd15e0516949bcb8

WHEN a user requests a fundamental financial-statement health check on a stock, THE PROMPT TEMPLATE SHALL return Chinese guidance covering profitability, growth, financial structure, dividend policy, and corporate governance, escalating the tool set with depth quick/standard/deep, and requiring every number to come from actual tool returns.

Derives from twsemcp.prompts.company-fundamental-healthcheck-prompt.company-fundamental-healthcheck

<a id="bawan.prompts.hotspot-monitoring"></a>
### bawan.prompts.hotspot-monitoring — Market hotspot monitoring prompt template

- type: requirement
- ears: event
- status: confirmed
- nature: presentation
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.prompts.hotspot-monitoring.md
- citations:
- TWSEMCPServer/prompts/market_hotspot_monitoring_prompt.py:4-111 (static) sha256:f2f52282e9779817bdedfeb97209b7ed140760fd88a8dc2c7c32409af9df0022

WHEN a user requests market hotspot monitoring, THE PROMPT TEMPLATE SHALL return Chinese guidance for scope news, trading, or comprehensive, directing the agent to detect hotspots from announcements, trading-activity indicators, and macro data, using only actual tool returns.

Derives from twsemcp.prompts.market-hotspot-monitoring-prompt.market-hotspot-monitoring

<a id="bawan.prompts.institutional-flow"></a>
### bawan.prompts.institutional-flow — Institutional investor flow prompt template

- type: requirement
- ears: event
- status: confirmed
- nature: presentation
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.prompts.institutional-flow.md
- citations:
- TWSEMCPServer/prompts/institutional_flow_prompt.py:4-84 (static) sha256:2ff454fbb0cbf78769a4ae8ac32e8cd38f07daf6cb702741f8a6eaa1007922c9

WHEN a user requests three-major-institutional-investor flow analysis, THE PROMPT TEMPLATE SHALL return Chinese guidance for targets market, stock, foreign_focus, and otc, directing the agent to fetch institutional buy/sell data, cross-check futures positioning, and use only real tool data.

Derives from twsemcp.prompts.institutional-flow-prompt.institutional-flow

<a id="bawan.prompts.investment-screening"></a>
### bawan.prompts.investment-screening — Investment screening prompt template

- type: requirement
- ears: event
- status: confirmed
- nature: presentation
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.prompts.investment-screening.md
- citations:
- TWSEMCPServer/prompts/investment_screening_prompt.py:4-163 (static) sha256:679976901ee27ee555cbd47828bdd40aaf391b5e7a4f95cf7c7d5210c9ce3391

WHEN a user requests investment screening, THE PROMPT TEMPLATE SHALL return Chinese guidance screening candidates by criteria (value, growth, dividend, momentum, comprehensive) and risk level (conservative, moderate, aggressive), and requires every recommendation to be based on actual tool returns.

Derives from twsemcp.prompts.investment-screening-prompt.investment-screening

<a id="bawan.prompts.pre-trade-risk-scan"></a>
### bawan.prompts.pre-trade-risk-scan — Pre-trade risk scan prompt template

- type: requirement
- ears: event
- status: confirmed
- nature: presentation
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.prompts.pre-trade-risk-scan.md
- citations:
- TWSEMCPServer/prompts/pre_trade_risk_scan_prompt.py:4-78 (static) sha256:bb068f191a06d38115274a99cafeac325d1020c4e69bfa6a293c8098677a2682

WHEN a user requests a pre-trade risk scan, THE PROMPT TEMPLATE SHALL return Chinese guidance that checks the target against TWSE and/or OTC risk lists (disposal, warning, trading-change, day-trading restrictions, margin/short-sale suspensions) and marks every list as hit or not-hit from actual tool returns.

Derives from twsemcp.prompts.pre-trade-risk-scan-prompt.pre-trade-risk-scan

<a id="bawan.prompts.registry"></a>
### bawan.prompts.registry — Prompt Registry

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.prompts.registry.md
- citations:
- TWSEMCPServer/prompts/__init__.py:33-40 (static) sha256:01bff04a79cdbddedf544eac11bfc337c4d3c56ea3bb6304e119e99950ffb52b
- TWSEMCPServer/prompts/__init__.py:43-53 (static) sha256:a96b6c42b731cde6345ade52cac009373ecb0988477a4fcf83ffbd3732ab77c5
- TWSEMCPServer/prompts/__init__.py:56-70 (static) sha256:0152287c902d5bdea8d43115c2c2b91a6bec99e1e02b53d8fab74c42be59c5f9

WHEN the prompt registry resolves a module's prompt, THE PROMPT REGISTRY SHALL return the single public function the module defines, and raise ImportError if the module does not define exactly one public function; WHEN a prompt's text names tools, THE PROMPT REGISTRY SHALL collect every get_xxx tool reference in it, union their source tags, and raise LookupError naming any referenced tool that is not registered; WHEN the server registers prompts after its tools, THE BAWAN SERVER SHALL register every discovered prompt module as an MCP prompt tagged with the sources of the tools its text names, failing fast if a module is broken or names an unregistered tool.

Derives from twsemcp.prompts.prompt-of, twsemcp.prompts.prompt-tags, twsemcp.prompts.register-all-prompts

<a id="bawan.prompts.stock-trend-analysis"></a>
### bawan.prompts.stock-trend-analysis — Stock trend analysis prompt template

- type: requirement
- ears: event
- status: confirmed
- nature: presentation
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.prompts.stock-trend-analysis.md
- citations:
- TWSEMCPServer/prompts/twse_stock_trend_prompt.py:1-71 (static) sha256:8cf6c2dab94f64d1ee5a348c88bd705ef7e672b0273acf06ed33b82ad044ca8d

WHEN a user requests trend analysis for a stock over a period, THE PROMPT TEMPLATE SHALL return Chinese guidance mapping short-, medium-, and long-term analysis to the corresponding bawan tool sets across technical, fundamental, chip, sentiment, and news dimensions, and forbid conclusions not backed by real tool data.

Derives from twsemcp.prompts.twse-stock-trend-prompt.stock-trend-analysis-prompt

<a id="bawan.prompts.taifex-derivatives"></a>
### bawan.prompts.taifex-derivatives — TAIFEX derivatives analysis prompt template

- type: requirement
- ears: event
- status: confirmed
- nature: presentation
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.prompts.taifex-derivatives.md
- citations:
- TWSEMCPServer/prompts/taifex_derivatives_prompt.py:4-81 (static) sha256:5fa469d23338daf58e6c11ab6875f1eea5087f23679a7f547fba2d2a3514f604

WHEN a user requests TAIFEX futures/options analysis, THE PROMPT TEMPLATE SHALL return Chinese guidance for scope sentiment, positioning, options_structure, or comprehensive, directing the agent to analyze derivatives positioning from TAIFEX OpenAPI data only.

Derives from twsemcp.prompts.taifex-derivatives-prompt.taifex-derivatives
