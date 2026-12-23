# Module bawan

<a id="bawan.backtest.data-adapter"></a>
### bawan.backtest.data-adapter — TW data adapter for the backtest engine (service.fetch-frame)

- type: design-decision
- ears: ubiquitous
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.9
- store path: specs/design/bawan.backtest.data-adapter.md
- citations:
- bawan/2026-12-12-bawan-spec-design.md:131-136 (static) sha256:291a103374928343637533e5d59c26f42ced4af3c11e2dcd068e67f2bef31d96

THE BAUAN BACKTEST STACK SHALL insert a data-adapter layer between the market-data layer and the backtest engine that converts bawan's TW OHLCV frames into the engine's input format at the single junction `service.fetch-frame`, so the maverick-derived engine and strategy library run on TW data without the engine needing to know where its data came from.

<a id="bawan.evals.interface"></a>
### bawan.evals.interface — Agent-eval interface (bawan-bundled)

- type: design-decision
- ears: ubiquitous
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.9
- store path: specs/design/bawan.evals.interface.md
- citations:
- bawan/2026-12-12-bawan-spec-design.md:131-136 (static) sha256:291a103374928343637533e5d59c26f42ced4af3c11e2dcd068e67f2bef31d96

THE BAUAN PLATFORM SHALL define its agent-eval interface in-project and bundle it with bawan rather than depend on an external eval service, retaining the maverick evals architecture (cases, judge, traces) behind an interface this project owns, so evaluation is a first-party capability.

<a id="bawan.platform.module-architecture"></a>
### bawan.platform.module-architecture — Namespace spec ids by target-architecture domain

- type: design-decision
- ears: ubiquitous
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.9
- store path: specs/design/bawan.platform.module-architecture.md
- citations:
- bawan/2026-12-12-bawan-spec-design.md:104-130 (static) sha256:0deda2f50359a2ed5912c2629b81e3f4782ca131153aad838dd59171c8294946

THE BAUAN SPEC SHALL give every node an id of the form bawan.<domain>.<feature>[.<aspect>], where <domain> is one of the target-architecture prefixes (platform, marketdata, derivatives, chips, technical, screening, backtest, portfolio, research, prompts, evals) rather than a legacy code path, so the module tree mirrors bawan's intended architecture.

<a id="bawan.platform.symbol-namespace"></a>
### bawan.platform.symbol-namespace — Model cross-cutting concerns as design decisions

- type: design-decision
- ears: ubiquitous
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.9
- store path: specs/design/bawan.platform.symbol-namespace.md
- citations:
- bawan/2026-12-12-bawan-spec-design.md:131-136 (static) sha256:291a103374928343637533e5d59c26f42ced4af3c11e2dcd068e67f2bef31d96

THE BAUAN PLATFORM SHALL model its cross-cutting concerns — the symbol namespace, module architecture, the data adapter layer, the screening API contracts, and the evals interface — as design-decision nodes in design/ rather than as per-domain requirements, because they define the system's "HOW" rather than its observable behavior.

<a id="bawan.screening.momentum-api"></a>
### bawan.screening.momentum-api — Momentum-screening API contract (bw_screen_momentum_*)

- type: design-decision
- ears: ubiquitous
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.9
- store path: specs/design/bawan.screening.momentum-api.md
- citations:
- bawan/2026-12-12-bawan-spec-design.md:83-84 (static) sha256:c6aaaf37fbf634b112ef462290a37d35dc6c4bba1bc55972e0c043d587c3f70e

THE BAUAN SCREENING LAYER SHALL expose the rubric-based momentum screen as its own LLM-facing API surface named bw_screen_momentum_*, separate from the value screen, with the maverick rubric adapted to bawan's TW data source and stock universe, so the two screening strategies stay parallel and independently callable.

<a id="bawan.screening.value-api"></a>
### bawan.screening.value-api — Value-screening API contract (bw_screen_value_*)

- type: design-decision
- ears: ubiquitous
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.9
- store path: specs/design/bawan.screening.value-api.md
- citations:
- bawan/2026-12-12-bawan-spec-design.md:83-84 (static) sha256:c6aaaf37fbf634b112ef462290a37d35dc6c4bba1bc55972e0c043d587c3f70e

THE BAUAN SCREENING LAYER SHALL expose the valuation screen as its own LLM-facing API surface named bw_screen_value_*, kept separate from the momentum screen, so a caller can run value screening without loading the momentum rubric and each API can evolve independently.

<a id="bawan.technical.port-audit"></a>
### bawan.technical.port-audit — P2d technical port — implementation & audit record

- type: impl-note
- ears: ubiquitous
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 1
- store path: specs/impl/bawan.technical.port-audit.md
- citations:
- bawan/2026-12-12-bawan-p2-ledger.md:102-111 (static) sha256:490e47129383f97349ba6d426a4edef21a1a7068cf3545969a06a00d426b7f34

P2d (technical / 技術分析) port complete in bawan-mcp; this node records the outcome and the store audit of 2026-12-14.

Implementation (see bawan/2026-12-12-bawan-p2-ledger.md §"Task log — Phase P2d"):
- Task A commit 7684c02: bawan/technical/{types,config,indicators,frame_indicators}.py + tests; 62 tests pass.
- Task B commit a337509: analysis.py, service.py, price_adapter.py (PriceHistorySource Protocol + PriceHistoryAdapter) + tests; full gate 1304 passed; import-layers contract "Technical layers are forward-only" KEPT.
- Task C commit bc85211: price_tools.py (verbatim TWSEMCPServer port, 2 tools), ta_tools.py (verbatim maverick port, R2 rename, 4 tools), bawan/technical/__init__.py chips-pattern wiring, registry.py R10 ruling SOURCE_TAGS bawan.technical {twse}→{twse,tpex}; fidelity diffs = only contract §1 adaptations; server tool count 104→**110**; full gate **1325 passed**; lint-imports 1 kept / 0 broken.
- Stack ruling R1: pandas>=2.3 (resolved pandas 3.1.2 / numpy 2.5.5); R7: tool modules take TYPE_CHECKING ToolRegistrar instead of runtime FastMCP.

Store audit (2026-12-14, wagui on .wagui/stores/bawan):
- reverse_report: 223 specs, all status=confirmed, 0 unknown ids; citation pass rate 223/223 = 100%.
- Full verify_citations: every cited source digest matches current reference files (no drift).
- Function coverage over technical-domain reference facts (7 files: TWSEMCPServer/utils/indicators.py, TWSEMCPServer/tools/analytics/price_tools.py, maverick-mcp/maverick/technical/{analysis,config,indicators,service,tools}.py): **51/64 = 79.7%** cited by confirmed specs. All 13 uncovered facts are private helpers: price_tools._fmt; analysis._round2/_last/_prev/_trend_direction; service._prepare_frame/_require/_levels/__init__/settings/_run/_prepared_frame; tools._require_service. All public functions, tools, indicators, and config accessors are covered.
- check_drift: no changed/moved/missing drift on cited sources.

Covered by the seven confirmed nodes bawan.technical.{analysis,config,indicators,indicators-ext,price-tools,service,tool-surface}.
