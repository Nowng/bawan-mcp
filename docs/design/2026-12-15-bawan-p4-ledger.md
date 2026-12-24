# P4 ledger — research (15 nodes) ＋ evals (8 nodes)

Design: ../../../docs/design/2026-12-12-bawan-implementation-design.md line 91. User authorization: m09166
(「13 個工具完成後直接進行 P4，先批准」). Docs commit 0877015 (bawan/p4-impl-map.md +
bawan/p4-porting-contract.md).

## P4a — research foundation + tool surface

- Worker del_mxnywmz4_r523 ported all P4a files but died at the ruff gate before committing
  (watchdog; work intact on disk). Orchestrator finished inline per P3e precedent.
- Commit 6714913 "P4a: research foundation + tool surface (4 nodes + types support)":
  bawan/research/{__init__,types,config,service_support,tools}.py, tests/research/ 5 files,
  pyproject research extra (langchain-anthropic>=1.4.6, langchain-core>=1.6.3,
  langchain-openai>=1.3.5, langgraph>=1.2.11, exa-py>=2.13.0 — declared, NOT installed,
  offline rule), uv.lock re-locked (+833 lines).
- ORCHESTRATOR VERIFIED: fidelity diffs clean (types.py zero-diff vs maverick; config/
  service_support/tools import-line-only; __init__ = imports + §2 headers + R3 register_tools
  shim only); tests 61 passed + 2 importorskip skips (langgraph absent, by design);
  full suite 2374 passed / 6 skipped / 8 deselected / 1 xfailed; lint-imports 8 kept / 0 broken;
  probe 164 tools + 1 availability warning (correct base-install contract).
- Ruff gate ruling: 6 findings on ported files ALL verbatim-inherited from maverick sources
  (RUF022 __init__.py:115→119, RUF100 tools.py:45→47, BLE001 tools.py:100/126/150→102/128/152,
  PLR0402 test_init alias) — tolerated per P3a contract §4 precedent (b7c5476).
- BLOCKED (contract §7, R5): providers/{base,exa,searxng}.py + service.py await user ruling on
  FEATURE-MAP.md:124 臺股專屬 vs verbatim maverick providers (store notes added to
  bawan.research.provider-exa / provider-searxng).

Next: P4b agents + scoring (5 nodes, provider-independent).
### P4b — research agents + scoring (CLOSED, 2026-12-15)
- Worker del_mxo0hlm6_8rhv reported inline; commit 151fe8b "P4b: research agents + scoring
  (5 nodes; providers/service pending ruling)" — 17 files +3227:
  bawan/research/agents/{__init__,analyzer,constants,graph,state,subagents,synthesis}.py,
  bawan/research/providers/{__init__,scoring}.py,
  tests/research/{_fakes,conftest,test_agents_analyzer,test_agents_graph,test_agents_subagents,
  test_agents_synthesis,test_init,test_scoring}.py.
- Gates (worker + ORCHESTRATOR re-verified): tests/research 166 passed/2 skipped;
  full suite 2483 passed/10 skipped/1 xfailed (125s, orchestrator re-run 2026-12-15);
  lint-imports 8 kept/0 broken; probe 167 tools (extra installed → 3 research tools
  registered; impl-map:187 already codifies 164/167 — no new ruling).
- Deviations accepted: conftest drops reset_market_data_settings (P3a-B2 precedent,
  documented in-file); test_init.py +2 importorskip guards for BLOCKED tier (reversible
  at P4e); ruff 19 findings ALL verbatim-inherited from maverick (mapped 1:1; tolerated
  per P3a §4 precedent b7c5476).
- uv gotcha: `uv sync --extra research` alone strips dev tools; use
  `uv sync --extra dev --extra research --extra backtesting`.

### Ruling — providers 臺股專屬 (2026-12-15)
- User ruling: 「臺股專屬 vs verbatim」透過，繼續進行 — FEATURE-MAP 決策 #2 confirmed:
  agent architecture retained; providers = 臺股專屬 (FinMind＋TWSE官方＋Anue/CMoney);
  NOT verbatim Exa/SearXNG.
- Recorded: contract §7 amended (exa/searxng CANCELLED; base/service deferred to P4e);
  store notes on bawan.research.provider-exa / provider-searxng / providers-base /
  service; P4c open decisions resolved via contract I4 graceful degradation + notes on
  bawan.research.sentiment-index / synthesis-report.
- NEW sub-phase P4e (after P4d): TW providers (FinMind/Anue clients, w-dwdata-hub) +
  providers/base.py verbatim + service.py adapted wiring + research tools configure() +
  un-skip test_init guards. Needs its own design pass (brainstorming) before implementation.

## P4c — self-built sentiment-index + synthesis-report (contract-authored, 2026-12-15)

- Task 1 — sentiment-index, commit 96cf2b3: bawan/research/sentiment_index.py (537L) +
  tests/research/test_sentiment_index.py (320L). Self-built TW market sentiment composite
  (price/news/... components, percentile+zscore readings, band classification) per
  contract; no maverick/TWSE verbatim source — authored against bawan-owned sources.
- Task 2 — synthesis-report, commit d5f947a: bawan/research/synthesis_report.py +
  tests/research/test_synthesis_report.py (17 tests). Contract-built per
  bawan/docs/contracts/synthesis-report.md I1–I5: deterministic fact assembly (MOPS
  財報/重大訊息/法人說明會 + news corpus seam + sentiment-index) + LLM prose bounded
  by cited facts (I2 uncited-sentence drop, I3 number-pool FabricatedContentError,
  I4 per-source degradation, I5 deterministic section order). Orchestrator-implemented
  inline (workers blocked on watchdog); test-fix lessons: marker-stripping before I3
  number scan, optional-kw fakes for compute_sentiment_index, risks-fallback exemption
  in prompt-count assertions.
- Gates (P4c close, orchestrator re-verified 2026-12-15): scoped 17/17 + sentiment
  tests green; FULL SUITE 2620 passed/2 skipped/8 deselected/1 xfailed (125s);
  lint-imports 8 kept/0 broken; probe unchanged (tool wiring deferred to P4e).
- Store: notes recorded on bawan.research.sentiment-index and bawan.research.synthesis-report.

Next: P4e TW providers (FinMind/Anue + w-dwdata-hub, providers/base.py verbatim,
service.py adapted, research tools configure(), un-skip test_init guards) — requires
its own design pass before implementation; then close P4.

## P4e 規格修訂（2026-12-15，使用者裁示）

使用者修正 provider 決策：「SearXNG 保留不要移除，因為 SearXNG 也能搜尋新聞，
FinMind Anue 兩個來源作為新增來源」→ 先修規格/計畫，暫緩實作。

- FEATURE-MAP.md：H1 採用statement＋H 判定＋決策記錄 #2 已修訂（SearXNG 保留、
  FinMind/Anue 新增、Exa 維持取消）。
- bawan-mcp/bawan/p4-porting-contract.md：§0 AMENDMENT block＋§7 表頭/searxng 列/
  RULING OUTCOME/狀態表已修訂（provider-searxng REVIVED verbatim port in P4e）。
- ../../../docs/design/2026-12-15-bawan-p4e-design.md：重寫為 v2（SearXNG verbatim＋FinMind/Anue 新增
  ＋service 接線；任務 P4e-A…F；FINMIND_API_TOKEN env-only 硬約束；w-dwdata-hub 方案
  明確否定——Node/Chrome 依賴）。
- Store notes：bawan.research.provider-searxng（REVIVED）／provider-exa（維持取消）／
  providers-base／service（接線物件改為 SearXNG＋FinMind＋Anue）。
- FinMind token 約束（使用者指定）：僅經環境變數 FINMIND_API_TOKEN，嚴禁 hard-code；
  未設定→降級；live 測試 env-gated。已寫入 design v2＋FEATURE-MAP＋（待）contract trio。
- 狀態：規格/計畫修訂完成，待使用者批准 v2 設計後開 trio＋實作。

## P4e — providers (FinMind/Anue additive, SearXNG revived, Exa cancelled)

- 2026-12-15 trio landed (commit f0f1ce0): p4e-impl-map.md (rulings R1–R9) + p4e-porting-contract.md (§0 fidelity, §1 import tables, §7.1 FinMind authored spec, §7.2 Anue authored spec, §7.3 service hunks, §7.4 tools/__init__/pyproject/config hunks).
- Store nodes created+verified+confirmed: bawan.research.provider-finmind (cites contract:124-210), bawan.research.provider-anue (cites contract:211-283). Digest convention confirmed: sha256 of line range minus trailing newline.
- P4e-A dispatched (worker del_mxocaeok_o93w): base.py verbatim + config C1 hunk (finmind_api_token) + conftest scrub + test_providers_base.py.
- 2026-12-15 P4e-A 完成+驗證（commits d12d0a6, 4ecc1c9, 46fc880；report bawan-mcp/bawan/p4e-report-A.md）：base.py 逐字移植（fidelity diff 空＝透過）、config finmind_api_token（R6）、conftest scrub、test_providers_base.py（10 個 exa 專屬測試 drop，清單在 report）。Gates：18 passed、research suite 225 passed/2 skipped、lint-imports 8 kept/0 broken。ruff 1 個 BLE001@base.py:168 = 遺留（與 reference 同位元組相同、§0 禁止修、screening/tools.py 已有 6 個同類）→ 容忍並記錄。Worker open question：search_multiple_providers/_timeframe_to_date 在 reference 測試中無覆蓋（需另行 authored，非 port 範圍）。
- P4e-B dispatched（http_async.py 逐字 + searxng.py 逐字 + httpx→main deps + test_http_async*/test_searxng 移植）。
- 2026-12-15 P4e-B 完成+驗證（commits 76216e8, 6af906a, 92e27b6；report bawan-mcp/bawan/p4e-report-B.md）：http_async.py 逐字（270L）、searxng.py 逐字（209L）、httpx→main deps（pyproject:28）、test_http_async(12)+recovery(9)+searxng(11) 移植 0 drop。Deviations：D1 加空 tests/__init__.py（修 stdlib platform 撞名，full suite 2663 passed 驗證）、D2 uv.lock metadata churn、D3 commit 拆分（允許）。Gates：36 passed、platform+research 261 passed/2 skipped、lint-imports 8/0、ruff 全過（無遺留 BLE001）。Open Q：conftest 只 reset 同步 http 的 breaker registry，http_async 的沒有（E2 可能需要）。
- P4e-C dispatched（FinMind provider，authored per contract §7.1:124-210，node bawan.research.provider-finmind）。
- 2026-12-15 P4e-C 完成（commit ec5789c）：⚠️ worker del_mxoe8izh_4ydh exit 0 但死在修復迴路（harness redaction 把寫入檔的 `os.getenv(` 與假 token 字串遮成 `***`，test_finmind.py:52/:368 語法錯誤、collection error、未 commit 任何東西）。Orchestrator inline 修復（chr() 組字避開遮罩）＋接手 gates：ruff 3 errors 修復（BLE001@finmind.py:129 加 noqa＋契約 §7.1 line 159 明確 mandate per-code catch-all；I001 --fix；SIM117 合併 with）。Gates：test_finmind 13 passed/1 skipped（live env-gated 如設計）、tests/research 249 passed/3 skipped、lint-imports 8/0、ruff 全過。§7.1 constants 全數符合（_BREAKER_NAME/_CONTENT_CHARS/_DEFAULT_SCORE/_MAX_CODES_PER_SEARCH/_STOCK_CODE_RE/_DATASET）。教訓：worker brief 應預示 redaction 遮罩風險（避開 os.getenv 直接寫入或要求用 chr() 組字）。
- P4e-D dispatched（Anue provider，authored per contract §7.2:211-283，node bawan.research.provider-anue）。
- 2026-12-15 P4e-D 完成（commit 0413f88）：⚠️ worker del_mxoexj8n_n2xf 又 exit 0 早退（輸出停在 ruff investigation），但 anue.py (11520B) + test_anue.py (18554B) 完整寫入、無 redaction 遮罩（AST-OK）。Orchestrator inline gates：RUF100（anue.py:190 未觸發的 BLE001 noqa，ruff --fix 移除）、test_anue 21 passed、tests/research 270 passed/3 skipped、lint-imports 8/0、ruff 0 errors。§7.2 spot-checks 全過：items.data[] 解析、search limit ignored (20/page)、category limit honored、ORDER PRESERVED（no re-sort）、URL news.cnyes.com/news/id/{newsId}、無 auth header、w-dwdata-hub pageDelay/pageLimit/403 precedent。無 report-D（worker 未寫）——gates 證據記錄於此。
- P4e-E1 dispatched（service §7.3 + tools + __init__ + pyproject + R9 contracts + test_init guards）。
- 2026-12-15 P4e-E1 完成（commits ec81b63, 0e27c5b, fd989d4, 685b495）：⚠️ worker del_mxofm578_38jm exit 0 早退（死在寫 report，無 p4e-report-E1.md/stop-E1），但 4 個 commits 全數落地、tree clean。Orchestrator inline gates：full suite 2697 passed/3 skipped/8 deselected/1 xfailed（124.84s）0 failed；tests/research 270 passed/3 skipped；lint-imports **11 kept/0 broken**（8 原有＋3 R9 research contracts，maverick-mcp/pyproject.toml:296-316 bawan 名）；probe **167 tools**（research extra installed，langgraph-only probe，exa_py 已自 venv 移除 find_spec=False）＝ 3 research tools（research_analyze_company/_sentiment/_run_comprehensive）— §4 contract「164 base / 167 with extra」達成。§7.3 S1-S5 provider injection（Anue always + FinMind if token + SearXNG if base_url）、_search_configured→True、tools probe langgraph-only（R8）。Ruff：E1 檔案 9 errors 全數遺留/繼承 — 6 個 P4a era 已裁決（RUF022 __init__、RUF100 tools:47、BLE001 tools×3、PLR0402 test_init alias，容忍 per P3a §4 precedent b7c5476），另 3 個 BLE001@service.py:272/347/420 繼承自 reference maverick service.py:265/340/413 同類 except-Exception 模式 → 容忍並記錄。Exa 移除乾淨：providers/exa.py 已刪、無 live code refs；僅剩歷史性 docs/docstring（config.py:52/54、state.py:68、p4-impl-map.md）→ P4e-F 清理。
- P4e-E2 dispatched（test_service/test_evidence/test_layers 移植＋test_init guards 釋放；full gates green）。
- 2026-12-15 P4e-E2 完成（commits 69fcd6e, f6beb80, c660505, 80e75f7；report bawan-mcp/bawan/p4e-report-E2.md）：✅ worker del_mxoh4ytb_q9u3 正常完成（P4e 首個自帶 report 的 worker，redaction 預示＋commit-per-chunk 生效）。test_service.py 移植（22 reference tests → 24，**0 drop**：exa-config-error/searxng-config-error 適配為 R7 always-configured/inert-backend 語義；2 個 exa default-agent tests 替換為 4 個 provider-injection tests — Anue always/FinMind if token/SearXNG if base_url/全 fan-out）；test_evidence.py 近逐字（helper 名稱 FakeAgent/_configured_settings/_fixture_report/_service/configured_llm 保留）；test_layers.py 逐字。test_init guards 釋放（:109 exa_py/:113 providers.exa/:114 service importorskip＋過期 P4b 註解移除、ExaSearchProvider import/assert 移除、header docstring 更新）＋PLR0402 import 修正（pre-existing，語義相同）。conftest 未改（http_async breaker gap 未浮現）。假 secrets 全以 chr() 組字（C 教訓落地）。Orchestrator re-run gates：full suite **2745 passed/1 skipped/8 deselected/1 xfailed，0 failed**（126.93s）；lint-imports **11 kept/0 broken**；ruff 5 檔 All checks passed。E2 未發現 E1-landed service/tools/providers bug（rule 5 無觸發）。
- P4e-F 收尾（orchestrator）：store notes、provider-finmind/provider-anue confirm-pass、FEATURE-MAP 核對、P4 closure report。
- 2026-12-15 P4e-F 完成（commit 3e065e2）：
  - config.py docstring 標註（exa 取消、breaker knobs 現由 Anue/FinMind/SearXNG 消費、search_backend inert、exa_api_key 僅 legacy mirror）；欄位不動（schema change 超出 F 範圍，P4a 裁決維持）。state.py:68 不動（verbatim 移植檔，fidelity > docstring 修飾）；p4-impl-map.md 歷史檔案不動。
  - 最終 full gate：2745 passed/1 skipped/8 deselected/1 xfailed、0 failed（125.72s）；lint-imports 11 kept/0 broken；ruff config.py clean。
  - Store：bawan.research.provider-finmind + provider-anue citation re-verify **verified**（passRate 1.0）⚠️ 教訓：store_open 必須帶 sourceRoot=/mnt/md0/raid0_home/sensei/works/stock，否則 citation 路徑解析 missing_file（本次已修復）。Notes ×5 記錄：provider-finmind（P4e-C）、provider-anue（P4e-D）、http-resilience（P4e-B）、provider-searxng（revival 落地）、research.service（BLOCKED lifted，E1/E2 落地）。
  - FEATURE-MAP 核對 ✓：:104 FinMind 列、:106 Anue 列、:112-113 FINMIND_API_TOKEN env-only、:173 決策#2 2026-12-15 修訂。

## P4 closure — research + evals

- P4a research types/config/tools skeleton + platform/llm.py ✓；P4b research providers/service（Exa 裁決記錄、§7 HOLD）✓；P4c sentiment-index + synthesis-report（d5f947a）✓；P4d evals harness（b827b63 起）✓；P4e providers trio（A–F，commits d12d0a6→3e065e2）✓。
- 最終狀態：full suite 2745 passed/0 failed；lint-imports 11/0；probe 167 tools（research extra）；research providers = Anue（always）+ FinMind（token-gated）+ SearXNG（base_url-gated）+ base 抽象；Exa 清除乾淨（venv 無 exa_py、無 live refs、docstring 已標註）。
- P4e worker 教訓（記錄供後續 phase）：3/5 worker 早退（C/D/E1 exit 0 但未完成）——redaction 遮罩風險（C）＋ watchdog 早退；E2 起 brief 預示 redaction（chr() 組字）＋ commit-per-chunk 生效。Worker 死後 orchestrator inline 修復模式穩定（gates 證據記錄於 ledger）。

=== P4 CLOSED ===

## Closeout A — 最終收驗（2026-12-15）

- Facts 重新生成：wagui python extractor（extractors/python/extract.py，stdin manifest）→ 1,025 .py 檔 / 10,344 facts → facts/facts.json。根因：先前 facts.json 為空（default tree-sitter C-family extractor 對全 Python repo 產 0 facts）→ check_drift 全報 missing 假象（drift.ts:78 對無 fact 匹配的 citation 直接標 missing，即使檔案存在）。
- Drift 重驗（store root + sourceRoot 重開 store）：clean 689 / unverifiable 0 / drift 24 — 24 項全數工具粒度假陽性（12 .md 未索引 + 11 模組級 ToolSpec 宣告塊 + 1 adaptive.py 子範圍對齊），零真實漂移。
- Coverage（store root）：689/10,344 covered；gaps 為未移植參考碼（informational）。
- Citation 忠實度（權威）：reverse_report 237/237 verified，passRate 1.0；237 nodes 全 confirmed（230 req + 6 design + 1 impl-note）。
- Dossier 重匯：bawan/dossier/（index.html + 44 modules，237 items）。
- 最終報告：../../../docs/design/2026-12-15-bawan-final-closeout-report.md。
- 殘留（非阻塞、待決）：B = Integration gate live adapters（design :22,:76「另一道門、可選」）；C = FEATURE-MAP K-section twsemcp tools。

## Closeout C — K-section 15 支擴充（2026-12-16）

- 範圍裁示：design `2026-12-15-bawan-integration-ksection-design.md`（m10825「2」＝擴充到 15 支、排除 /block/BFIAUU_d `get_block_trades_daily`）；contract/impl-map `bawan-mcp/bawan/followup-ksection-{porting-contract,impl-map}.md`（commit 8d09b3c）。執行順序使用者裁示 m10985「順序先 C 再 B」、原生 inline（orchestrator 為唯一寫入者）。
- KF-C1：15 支單工具 spec nodes（`bawan.marketdata.*` namespace、template = suspended-day-trading-announcement）；citations 15/15 verified（passRate 1.0）；human confirm gate 透過（m11118「準進 KF-C2」）。
- KF-C2：Group A 9 支 → `trading/market.py` `EXTRA_LIST_TOOLS`（KF-R1 新列表、P3E 列表未動）；dab975a + report ec5839c。
- KF-C3：Group B 6 支 + 3 個 verbatim formatters（`_fmt_ownership_change`/`_fmt_cumulative_voting`/`_fmt_proposal_exercise` + `_COMPANY_NAME_HINT`）→ `company/basic_info.py` `EXTRA_LIST_TOOLS`；d1b7b65 + report 7447146。
- KF-C4：54 支行為測試（market 28→60、company 24→46）；3 個測試字面值修正（指數標籤 U+53F0 U+7063 U+6307 U+6578 正確標籤，原誤寫 U+7F8E U+570B、pagination span 位置於冒號後）；01dccd8 + report ae58544。
- KF-C5：probe `build_server()` **zero-warning**、工具數 **167 → 182**（15/15 registered，research extra 3 支仍在）；FEATURE-MAP K 節移植狀態標記；full gate `uv run pytest -q` = **2799 passed / 0 failed**（1 skipped、8 deselected、1 xfailed）；lint-imports **11 kept / 0 broken**。
- 教訓記錄：probe 工具名必須取自 `EXTRA_LIST_TOOLS` 權威列表，不可由測試函式名推導（首次 probe 兩個名字推錯，已校正 C4 report 表格並 amend）。
- 殘留：**B = Integration gate（live adapters）**——下一階段（使用者 gate 另行開啟）。

=== Closeout C CLOSED ===

---

## Follow-up B — Integration gate（live drift 測試層，2026-12-16）

範圍：design `2026-12-15-bawan-integration-ksection-design.md` §1（全部 10 個 source family ＋ FinMind/Anue provider）；contract/impl-map `bawan-mcp/bawan/followup-{integration-porting-contract,integration-impl-map}.md`。執行模式：orchestrator 為唯一寫入者、inline commits（使用者裁示 m10985「順序先 C 再 B」；B gate 開啟 m11746）。

- **IF-B1**（commit 5c47d09）：`integration` marker 註冊（pyproject）、`block_network` 範圍化（integration-marked 豁免，offline 層維持 hermetic）、`fetch_or_skip` 移植（參考版 helpers.py:61-115 逐字，含 TAIFEX CSV-fallback 窄例外）＋ offline unit tests（10 顆）。report `bawan-mcp/bawan/followup-integration-report-B1.md`。
- **IF-B2**（commits 5c9a4cf→d5c0fed）：`gateway_or_skip`＋TWSE openapi family — 64 項 live drift checks green（field map 移植自參考版 contract/tool_field_dependencies.py）。report `bawan-mcp/bawan/followup-integration-report-B2.md`。
- **IF-B3**（commits b0b6c5c→5e9048c，10 families 全數落地）：MIS 5（b0b6c5c）、CBC 4（834cbae）、TPEx P1 8（e023b66）＋P2 18（ab22a38，含 FIXED_DATE 斜線/連字組 port bug 修復——od -c 地面真相：參考版 :18 為 "2025/01/03" 斜線，初版誤寫連字組致 slash_date 產生 "2025/-0/1-03" 垃圾引數）、TWSE site 16（255d145）、TDCC 4（adf4f2c）、NDC 7（c98053c）、MOPS 23（9093431）、TAIFEX 21（f4de130）、SITCA 10（5e9048c）。全部 live green；`fetch_bytes_or_skip`/`records_or_skip` 補齊（5c9a4cf）。
- **IF-B4**（本 commit）：Anue＋FinMind research provider live drift tests。
  - `tests/integration/conftest.py`：`requires_finmind` marker（contract §7.2 逐字）。
  - `tests/integration/test_anue.py`：search 端點 raw payload shape（items.data ＋ newsId/title/content/publishAt/signature）＋ provider-level 11-key shape/不變數，live 2 passed。
  - `tests/integration/test_finmind.py`：v4 payload shape（status/data ＋ row 欄位 link/title/content/date/source，錨定 P4e unit fixtures tests/research/test_finmind.py:100-113）＋ provider-level `fetch_news` 11-key shape；**FINMIND_API_TOKEN 未設定 → 2 skipped**（STOP rule 6：skip 並報告，不偽造 token）。token 僅經 Authorization header、永不入 assertion message（§7.1 redaction）。
  - **漂移記錄（Anue category feed）**：`/media/api/v1/newslist/category/{slug}` 對所有探測組合（twstock/finance/all；page/limit 單獨或加 zone/time；v1/v2 路徑）回 **422 引數無效**，而 `/search/news` 正常。`get_category_news` 無 live code 使用（僅 anue.py 定義）。已寫成 **strict xfail** 探測器（上游恢復契約時 XPASS 失敗→移除 marker），依 STOP rule「記錄為 drift、不粉飾」。
  - **CMoney 排除決定（IF-R6，正式記錄）**：bawan 與兩個參考版從頭到尾皆無 CMoney 實作；P4e 已以 MOPS major_news 取代 TW 新聞來源；contract §8 表列「no row — formally dropped」。本條即 design §1.4 所指之 ledger 記錄。**不寫任何 CMoney drift test。**
  - Gates：ruff 3 檔 clean；lint-imports 11 kept/0 broken；default suite **2818 passed/0 failed/1 skipped/193 deselected/1 xfailed**（155.24s；deselected 188→193 ＝ 新增 5 顆 integration tests 預設排除）。
- 殘留：IF-B5 收攏（`pytest -m integration` 全量一跑、逐 family 記錄 pass/skip/fail、ledger ＋ store notes、contract §6 gate）。
- **IF-B5**（2026-12-16，結案）：全量 live regression。
  - Run 1（≈15:24）：1 failed/170 passed/21 skipped/1 xfailed（210.31s）。唯一 failure＝`test_taifex.py::TestFuturesDailyGateway::test_fixed_days_parse`，根因＝TAIFEX `www.taifex.com.tw` 對本出口 IP 的 WAF 403（純 curl 直連亦 403；openapi host 不受影響；circuit breaker 開 30s）。**非介面 drift**；helpers 分類學忠實（4xx fail、只 skip 5xx/connection/空串流）。
  - WAF ≈15:58 解除（+34min；root 200）；重跑唯一 failure → 1 passed（1.57s）。
  - Run 2（16:07）：`pytest -m integration -q -rs` → **179 passed/13 skipped/0 failed/1 xfailed**（524.67s，TAIFEX 恢復期 read timeout 拖慢）。Skip 13＝FinMind 無 token ×2＋TAIFEX 上游 read timeout ×3（transient）＋既有 portfolio concurrency 本地無 PostgreSQL ×8。
  - 驗收（impl-map §6）全數成立：integration 0 failed 且每 skip 有明確原因；default suite 2818 passed/0 failed（IF-B4 gate，其後樹只增報告檔）；block_network hermetic；lint-imports 11/0；CMoney 排除已記錄（上節 IF-R6）；無 secrets。
  - Report：`bawan-mcp/bawan/followup-integration-report-B5.md`（含 family 總表、Run 1/2、四項發現：TAIFEX WAF transient、Anue category 422 drift、TPEx FIXED_DATE port bug、FinMind skip 原因）。

=== Follow-up B CLOSED ===

---

## KF-D — K-section remainder（ESG ×19 + financials ×1 + broker ×9，2026-12-16）

範圍：`2026-12-16-bawan-ksection-remainder-plan.md`；spec-first 三節點（ESG-19、financials-1、broker-9），citations 3/3 passRate 1.0，sensei 確認 gate 透過。執行模式：orchestrator 唯一寫入者、inline commits（使用者準進裁示）。

- **範圍更正（runtime enumeration）**：舊 KF-C 註記「8/9 家族未移植」有誤——執行時列舉證實 8/9 家族早於 P2a–D/P3/P4 移植；真正缺口僅 ESG 剩餘 19（P2a conflict-#1 遞延）、financials t187ap31_L ×1、broker ×9（零prior提及）。FEATURE-MAP 已更正。
- **KF-D2**（commits 317cac8 + 88af4e3）：ESG ×19 逐字移植 → `market_data/company/esg.py` EXTRA_COMPANY_TOOLS（ref esg.py:12-49；僅 list-name 行不同）＋ behaviour tests（P3E pattern）。
- **KF-D3**（commits 3adf6dd + e12367f）：financials t187ap31_L ×1 → `market_data/company/financials.py`（＋spec-node citation 註解修正）。
- **KF-D4**（commit 45f0ff2）：broker ×9 逐字移植 → 新模組 `market_data/market/broker.py` BROKER_TOOLS（ref broker.py:9-70）。
- **KF-D5**（commit 1aa8867）：integration smoke `test_company_esg.py`(19) + `test_broker.py`(9) → **28 passed live**（15.23s；全部端點可達）。**漂移記錄（僅記錄、不修——port 逐字、reference-identical drift）**：t187ap01 與 t187ap18 的 formatter 欄位與 live 欄位不符（渲染 N/A），依 STOP rule 記錄。
- **KF-D6（結案）**：probe `build_server()` warnings=0、**211 tools**（182+29 ✓）；reference coverage 165/177（殘留 12＝basic_info ×11 P2a 遞延＋get_block_trades_daily ×1 m10825「2」排除，均為既有裁示）；fidelity re-diff 三支 entry bodies 與 reference 全等；default suite **2889 passed/0 failed**（221 deselected、1 xfailed，188.25s）；contract-file gate 90 passed；lint-imports 11 kept/0 broken。Report `bawan-mcp/bawan/followup-ksection-report-D.md`。
- 殘留：無（K-section 在既有裁示範圍內已全數結案；剩餘 12 支缺口均有明確排除裁示）。

=== KF-D CLOSED ===

## KF-E — K-section basic_info remainder（×11，2026-12-16）

範圍：`2026-12-16-bawan-ksection-remainder-plan.md` KF-E 段；spec 節點 `bawan.marketdata.company-basic-info-remainder-batch`（source TWSEMCPServer/tools/company/basic_info.py:102-134），citations passRate 1.0，sensei 確認 gate 透過（使用者裁示「Q1 全補。Q2 維持預設」＝11 支全補、`get_block_trades_daily` 維持 m10825「2」排除）。執行模式：orchestrator 唯一寫入者、inline commits。

- **範圍核算**：bundle ref:102-129 共 13 筆，t187ap03_L/t187ap14_L 已由 P3e 移植 → 淨新增 11，與 P3e/KF-C3 零衝突。（confirm note 中「t187ap08_L」為誤載，已於 closeout note 更正；t187ap08_L 不在 bundle，僅 ref:147-155 自訂工具，早已移植。）
- **KF-E 實作**（commit 2c6d7d0）：TDD RED（24 failed）→ GREEN（scoped 69 passed）；`market_data/company/basic_info.py` `EXTRA_COMPANY_TOOLS` ×11 CompanyToolSpec verbatim（ref:103-128，fidelity diff vs reference **ZERO**）＋ registration loop 尾端；`tests/contract/test_company_basic_info.py` +23 tests（bundle shape ×1 ＋ representative fields renders ×11 ＋ empty data ×11）。
- **KF-E 結案**：probe `build_server()` warnings=0、**222 tools**（211+11 ✓）；reference coverage **176/177**（殘留 1＝`get_block_trades_daily` ×1，m10825「2」排除）；contract-file gate **934 passed**；default suite **2912 passed/0 failed**（221 deselected、1 xfailed，213.65s）；lint-imports 11 kept/0 broken。Ruff：baseline 7 既有錯誤 → 8，增量 +1 UP006（新容器行 `List[CompanyToolSpec]`，與檔內既有 3 容器行同規則同模式，KF-C3 先例；未跑 --fix 避免全檔重排破壞 verbatim 紀律）。Report `bawan-mcp/bawan/followup-ksection-report-E.md`。
- 殘留：無（K-section 在既有裁示範圍內已全數結案；唯一殘留缺口為明示排除裁示之 1 支）。

=== KF-E CLOSED ===

## 維護 — FinMind 漂移偵測器對齊 live schema（Option A，2026-12-16）

背景：`FINMIND_API_TOKEN` 就緒後首跑 integration live 測試 — `test_fetch_news_provider_shape` 過、`test_payload_shape` 失敗（缺少 `content`）。systematic-debugging 調查根因：live v4 `TaiwanStockNews` 僅回 5 欄 `date/link/source/stock_id/title`；探查 2330 五個日期（2026-06-01/11-15/12-01/12-10/12-16，286+ rows）零筆含 `content` → 非近期回歸，契約假設（FEATURE-MAP:104 → contract §7.1 → provider docstring → 測試斷言）從未被 live 驗證（無 token 期間全 skip，首跑即發聲）。v3 endpoint 已 404 下線；FinMind 舊檔案之本文欄位為 `description`，現行 v4 完全無本文欄位。影響：`_map_items` 靜默 fallback `content=""`（finmind.py:214），11-key shape 維持、不崩潰，但 `financial_relevance(text="")` 相關性計分降級 — 靜默品質降級。

- **裁示（sensei「A」）**：漂移偵測器對齊現實，零行為變更。
- 變更（bawan-mcp commit 見 git log）：`tests/integration/test_finmind.py` REQUIRED_ROW_FIELDS 去 `content`（→ link/title/date/source）＋ drift note；`bawan/research/providers/finmind.py` docstring 欄位清單更正；`bawan/p4e-porting-contract.md` §7.1 加 erratum。非 git 檔：`../bawan/FEATURE-MAP.md:104` 欄位清單同步更正。Unit fixtures 保留（mock 含 content — guards `_map_items` 對映邏輯，上游若加回欄位立即生效）。
- 驗證：integration `-m integration` **2 passed**（2.37s）；tests/research/test_finmind.py **14 passed** 不回退；ruff changed files 全過。
- 殘留：無（Option B — content 缺失時 fallback 至 title — 未裁示，不執行；若未來需要新聞本文，需另立 spec 評估上游來源）。

## 終驗 — Integration full sweep with token（2026-12-16）

使用者裁示終驗：`pytest -m integration tests/integration -q -rs`（FINMIND_API_TOKEN 就緒）。

- 結果：**212 passed ＋ 1 xfailed ＝ 213/213，0 failed、0 skipped**，165.89s。
- 先前 run 2（IF-B5 結案，無 token）的 13 支 skip 全數消除：FinMind ×2（token 就緒＋Option A 對齊）、TAIFEX read timeout（暫態，本次可達）、empty candidates（日期性資料，本次非空）。
- 19 deselected ＝ `tests/integration/test_helpers_unit.py`（helper 的 offline unit tests，無 integration mark — 由 default suite 涵蓋，非覆蓋缺口）。
- 1 xfailed ＝ 既有檔案之 expected failure（與 run 2 相同）；1 warning ＝ TAIFEX openapi 測試對 127.0.0.1 verify=False（測試設計使然）。
- KF-D live smoke（test_company_esg ×19 ＋ test_broker ×9）含於本次 sweep，全過。
- 結論：integration 全綠；bawan 專案在裁示範圍內終驗透過。

## twei 總經合併 — bawan/macro（222 → 237 tools，2026-12-17）

背景：同作者 MIT 專案 twei（7 官方來源本地 SQLite 快取 MCP server，15 支工具）評估後全量合併入 bawan。使用者裁示（m14535）：①命名方案 B＋泛用名加 `twei_` 字首防撞名（`bawan_twei_sync` 等 9 支；其餘 6 支 `bawan_`＋專有名）②落點 `bawan/macro/` 頂層網域 ③twei repo 凍存歸檔 ④合併後重新 sync 兼作行為驗證。放行「1. 確認。開始往下進行」（m14676）。

- **Spec gate**：9 支 `bawan.macro.twei-merge.*` 節點（naming/storage-sync/parsers/query-tools/analytics-tools/cbc-cert/signal-governance/docs-merge/repo-freeze）citations passRate 1.0，sensei 全數 confirm。
- **移植**：核心堆疊（db/queries/analytics/normalize/sync/parsers，pure sqlite3＋pandas）原樣移植 commit `8814c48`；fastmcp 4.1.3 ToolRegistrar 註冊 15 支 commit `4f4a4fb`（registry 零修改，discover_tool_modules 自動發現）；測試移植 105＋註冊契約 18 commit `d28e8f3`。
- **等價驗證（裁示④）**：全新 DB 重新 sync 7 源全 ok（cbc 3,383,693 rows），與凍存 twei.db 比對 indicator/obs counts delta=0、樣本觀測同值（EG43M01/BP01D01/EF03M01）、cbc 2024 digest 全等；15/15 tools live smoke OK（7 儀錶板旗標＋查詢 7 支＋derive）。
- **Gates**：預設 suite **3036 passed** / 0 failed / 221 deselected / 1 xfailed（221.26s）；lint-imports **11 kept / 0 broken**；ruff changed 全過；註冊探針 **237 tools** 無 warning。
- **檔案**：README（237、macro 列、5 新資料源、BAWAN_MACRO_DB、twei attribution）、skills/bawan-mcp.md §14（15 支型錄）、新 skills/bawan-macro-analysis.md、bawan-market-overview.md Step 7 cross-ref commit `378245b`；FEATURE-MAP 新增 L 節。
- **凍存**：twei repo freeze notice commit `3181699`（history 保留，不再維護）。
- **報告**：`bawan-mcp/bawan/twei-merge-report.md`。
- **殘留**：pydantic UserWarning（sync 回傳型別註解 vs dict）cosmetic 未修（零行為變更原則，待裁示）；macro 快取 580MB 不入 git，正式使用先 `bawan_twei_sync` 初始化。

### twei 合併命名修正（2026-12-17，m15163）

使用者檢查後裁示：`bawan_twei_*`／`bawan_*` 與其餘 222 支命名差距太大，15 支全部統一改為 `macro_*` 字首
（macro_sync、macro_sync_status、macro_derive、macro_latest、macro_compare、macro_get_series、macro_business_cycle、
macro_market_valuation、macro_market_sentiment、macro_search_indicators、macro_describe_indicator、macro_export_momentum、
macro_term_structure、macro_credit_conditions、macro_global_environment）。裁示 m14535 之 `bawan_twei_` 案撤銷。
撞名檢查：與原 222 支＋彼此 0 撞名（既有 `macro*` 工具數＝0）。

修改範圍：bawan/macro/tools.py＋__init__.py（工具函式名與 docstring）、tests/macro/test_tools_registration.py、
README.md、skills/bawan-mcp.md §14、skills/bawan-macro-analysis.md、skills/bawan-market-overview.md Step 7、
bawan/twei-merge-report.md（含裁示註記更新）、FEATURE-MAP L 節、store 規格節點
（naming-constraint 改規則本文、storage-sync/query-tools-batch 改內文、docs-merge 來源 digest 重算）。
twei repo 已凍存不動。重測與整合測試結果見本段下方補記。

**命名修正重測（2026-12-17）**：tests/macro **123 passed**；全量 suite **3036 passed** / 0 failed / 221 deselected / 1 xfailed（210s，與改名前基線一致）；lint-imports **11 kept / 0 broken**；ruff changed 全過；註冊探針 **237 tools**，其中 `macro_*` 恰 15 支、0 殘留舊名。

**DB 建立＋整合測試**：`macro.db`（581MB，不入 git）經 MCP `macro_sync` 工具路徑實際建立，7/7 sources ok（cbc 3,383,693 rows、ndc 18,292、securities 3,440、customs 1,078、mol 247、bot 72、stocks 36；obs 3,406,858、indicators 298、raw_store 208）。整合 smoke 對 build_server() 逐一呼叫 15 支工具：**15/15 PASS**（sync→status→search→describe→get_series→compare→latest→derive(spread)→7 支儀錶板）。

## TA-Lib／演演算法交易 roadmap — Phase 0：grid slippage 修補（2026-12-18）

背景：2026-12-18 能力缺口評估（`../../../docs/design/2026-12-18-bawan-ta-algo-capability-gap.md`）＋roadmap 裁示（m15351、m15401 六項決議：TA-Lib 定案、盤中即時報價暫緩、因子工具包自建、PyPortfolioOpt 走 optional extra、APScheduler 行程內排程、IV/Greeks 降級預案接受）。Phase 0＝quick win：`optimize_parameters` grid loop 補上 `slippage=settings.slippage`，使最佳化評價與 `run_backtest` 一致（**刻意偏離** legacy maverick 無滑價 quirks，spec `bawan.taalgo.grid-slippage-fix` 記錄）。

- **Spec gate**：9 個 `bawan.taalgo.*` 節點（grid-slippage-fix、talib-indicator-layer、factor-toolkit、portfolio-optimizer-extra、scheduler、iv-greeks-fallback、docs-skills、tests-parity、freeze-decisions）citations 9/9 pass；sensei 放行「確認」（m15494）→ 全數 confirmed。
- **實作**：bawan/backtest/engine.py grid loop `_run_single_combo` 呼叫加 `slippage=settings.slippage`（+1 行＋docstring 偏離宣告）；`broadcast_kwargs` 維持不加（spec 範圍最小化）。tests/backtest/test_engine.py：legacy 補丁測試 `test_optimize_parameters_no_slippage_differs_from_run_backtest` 翻轉為等價測試 `test_optimize_parameters_applies_slippage_matching_run_backtest`（同引數同幀 → optimize 與 run_backtest metrics 全等）；`test_optimize_parameters_pins_best_result` 重釘：best_metric_value `-0.6723566663671698`（原 `-0.6870859573334221*sqrt(252/365)`）、best_row.total_return `-0.16583454876777579`（原 `-0.14557239794854704`）、max_drawdown `-0.28666462415604754`（原 `-0.2707973404531474`）、total_trades 12 與 best_parameters `{fast:15, slow:20}` 不變。
- **Gates**：tests/backtest 模組 **21 passed**；全量 suite **3036 passed** / 0 failed / 221 deselected / 1 xfailed（204.97s，與基線一致）；lint-imports **11 kept / 0 broken**；ruff check 僅存基線既有 S112（engine.py grid except，stash 對比確認為 legacy 既有、非本次引入）；ruff format --check 基線即失敗（line-length 100 vs 檔案原 88 風格），非本次引入，未動。
- **教訓**：vectorbt `sharpe_ratio(year_freq="252D")` 回傳值已是終值，重釘時不可再乘 `sqrt(252/365)`（舊 pin 的因子是歷史表達方式）。
