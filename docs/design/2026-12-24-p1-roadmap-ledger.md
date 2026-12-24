# P1 roadmap ledger — 盤後分析四大功能

- design: `docs/design/2026-12-24-p1-roadmap-design.md`（含 builder check 9 裁示）
- plan: `docs/superpowers/plans/2026-12-24-p1-roadmap.md`
- branch: `2026-12-24-p1-roadmap`
- SDD 程序: `.superpowers/sdd/2026-12-24-p1-roadmap/progress.md`

## Task 1 — options_compute_payoffs（期權組合到期損益）

- Commit: `a62b76d`（docs `8afdb38` 之後）
- Specs consumed: 設計檔案 §期權損益（plan Task 1，plan:96-130）；Black-76 純 numpy、無 I/O。
- 新增: `bawan/derivatives/options/`（service＋tools＋`__init__`）；工具殼慣例＝module-level `_service` seam＋`configure()`＋`_require_service()`；回 dict、例外轉 `{"status":"error","error":str(exc)}`。
- Gate: `.venv/bin/pytest tests/derivatives/options/ tests/macro/test_tools_registration.py -q` → 151 passed（log: task-1-tests.log）；tools 計數 267→268。
- 失敗處置: 無。

## Task 2 — technical_detect_patterns（K線型態偵測）

- Commit: `793dbf9`
- Specs consumed: 設計檔案 §型態識別（plan Task 2，plan:131-161）；形態計數 268→269。
- Gate: `pytest tests/technical/test_patterns.py tests/technical/test_patterns_contract.py tests/technical/test_talib_tools.py tests/contract/test_technical_tools.py tests/contract/test_technical_init.py tests/macro/test_tools_registration.py -q` → 95 passed（log: task-2-tests.log）。
- 失敗處置: 無。

## Task 3 — post_market_briefing（盤後日報編排）

- Commit: `0cf3527`
- Specs consumed: 設計檔案 §盤後日報（裁示2 編排層直接呼叫 `bawan/sources/*`、裁示5 best-effort 超時、裁示7 未釋出 note、裁示9 SOURCE_TAGS 新條目 `"bawan.briefing": frozenset({"twse","tpex","tdcc","mops"})`）。
- 新增: `bawan/briefing/`（service.py 六節＋tools.py＋`__init__.py`）；`registry.SOURCE_TAGS` 新條目；計數 269→270；`skills/bawan-mcp.md` 索引節。
- Gate: `pytest tests/briefing tests/macro tests/platform -x -q` → 190 passed；`pytest tests/contract -x -q` → 934 passed；ruff clean；lint-imports 13 kept。
- 失敗處置: 無。

## Task 4 — backtesting_from_screener（選股×回測橋接）

- Commit: `65a1654`
- Specs consumed: 設計檔案 §選股回測橋接（裁示8 未知 strategy_params key→error； consumes `ScreeningService.get_bullish/get_bearish/get_by_criteria`、`BacktestingService.run_backtest`、`merge_parameters`）。
- 新增: `bawan/backtest/service_screener_bridge.py`＋`bawan/backtest/tools.py` 工具殼（`_READ_ONLY_TOOLS` 14→15）；計數 270→271；bridge 契約測試 18 passed。
- 契約約束: import-linter「backtest service and tools never import other domains」列 `tools.py` 但不列 `__init__.py`/bridge → bridge 得 import `bawan.screening.types`，tools.py 只 import 同域 bridge。
- Gate: `pytest tests/backtest tests/macro tests/platform tests/briefing -q` → 583 passed；lint-imports 13 kept 0 broken；ruff clean。
- 失敗處置: 無。

## Task 5 — 全量回歸＋wagui 收尾

- Gate 全錄:
  - 全量: `PATH="$PWD/.venv/bin:$PATH" pytest -q` → **3565 passed, 223 deselected, 1 xfailed**（macro 計數斷言 271 綠）。
  - `ruff check bawan/ tests/` → clean（`ruff check .` 之 66 errors 全在 `docs/scripts/`＝既存、gate 範圍外）。
  - `lint-imports` → **13 kept, 0 broken**。
  - `wagui_wg_scan`（incremental）→ facts.json 2026-12-24 17:22 更新。
  - `wagui_wg_coverage`（kind: function）→ denominator 6291 / covered 713。
  - `wagui_wg_verify_citations`（P1 九 node）→ **9/9 verified**（初始 8/9；見下失敗處置）。
- wagui store（只經 `wagui_wg_spec_*` API）:
  - 新增 4 requirement nodes（status: under_review）: `bawan.derivatives.payoff-tool`、`bawan.technical.pattern-tool`、`bawan.briefing.post-market-tool`、`bawan.backtest.screener-bridge`。
  - 新增 4 impl-note nodes（sources 指向實作位置、edges 連回 requirement）: `*.impl-1` ×4。
  - 既有 node `bawan.platform.registry.source-tags`: note 記錄 SOURCE_TAGS 變更（本體未改）。
  - 規格矛盾: 無（未實作中發現新矛盾；若有當轉 under_review 不繞過）。
- 失敗處置:
  1. 首次全量 pytest 紅：`tests/backtest/test_layers.py` `AssertionError: lint-imports not on PATH` → 修為 PATH 字首含 `.venv/bin` 再跑（非程式碼問題）。
  2. citation digest_mismatch ×1：`bawan.platform.registry.source-tags` 引 `registry.py:81-86`，但 Task 4 在 SOURCE_TAGS 插入條目後 `source_tags()` 移至 `:95-102` → 經 spec API 更新 citation 行號＋重算 digest（`sha256:8c2dc870…`），EARS 本體未變，複驗 verified。