# P2 roadmap ledger — 河流圖／健檢／價格警示／開放選股

- design: `docs/design/2026-12-24-p2-roadmap-design.md`（commit `017f6d1`，含五項裁示）
- plan: `docs/superpowers/plans/2026-12-24-p2-roadmap.md`（commit `95d33c2`）
- branch: `main`（Native 內聯執行；使用者核准 m02354：警示 universe＝enabled 規則即 universe、scheduler 共享單例、one-shot 留痕不推播）
- 工具計數: 271 → **278**（7 支：`get_pe_river_chart`、`get_company_health_check`、`portfolio_price_alert_add/remove/list`、`price_alert_check`、`screening_run_custom`）

## Task 1 — get_pe_river_chart（本益比河流圖）

- Commit: `53f8d98`（補契約漏網 `209ad3c`：tests/contract/test_market_simple.py 補列）
- Specs consumed: 設計 §1a（plan:134-182；design:62-71）；BWIBBU_d spike——月財報 PE 逐日歷史足以繪帶；3 年週抽樣≈150 點；bands 5/25/50/75/95；當前落帶＋判定；上櫃無估值→data_notes 誠實標註。
- 新增: `bawan/market_data/services/valuation_history.py`（RiverBand＋compute_river_bands）＋`bawan/market_data/market/valuation_river.py`（工具殼）＋`market/__init__.py` wiring；測試 test_valuation_history.py＋test_valuation_river_contract.py；計數 271→272；skills 索引＋`### get_pe_river_chart` 節。
- Gate: pytest 2971 passed / 223 deselected / 1 xfailed；ruff clean；lint-imports 13 kept 0 broken。
- 失敗處置: 首輪 work 未落 disk（session 中斷 git status 乾淨）→ 重做勘察後照 plan TDD 重跑；教訓記於收尾節⑥。

## Task 2 — get_company_health_check（財報健檢評分）

- Commit: `c3fd4d6`（含 skills 索引＋計數 272→273）
- Specs consumed: 設計 §1b（plan:183-236；design:72-82）；MOPS 字串解析＋純函式評分；五維度權重 30/20/20/15/15、13 準則閾值；分級 A–D；無憑空數字（缺料→insufficient_data）。
- 新增: `bawan/market_data/services/fundamentals_numeric.py`（to_float：佔位字串「-」「保留」「未分類」＋startswith(「適用」)→None、括號負數、尾端單位剝離）＋`bawan/market_data/services/health_check.py`（score_company_health 純函式）＋`bawan/market_data/mops/health_check.py`（MOPS 事實組裝工具殼）；測試 3 檔（fundamentals_numeric 14 cases＋health_check＋contract）。
- Gate: pytest market_data＋macro＋contract 綠；ruff（UP037 註解引號＋B905 zip strict 手修）；lint-imports 13 kept。
- 失敗處置: ruff --fix 先行後仍有 UP037/B905 手修兩處。

## Task 3 — pf_price_alert_rules（警示規則表＋管理 3 工具）

- Commit: `d11f749`
- Specs consumed: 設計 §2a（plan:237-279）；五類 condition_type 封閉列舉（price_above/price_below/change_pct_above/change_pct_below/volume_spike）；caller-commits 慣例。
- 新增: `bawan/portfolio/data.py` 表＋add/remove/list（caller-commits）；`bawan/portfolio/tools_alerts.py` 三工具（seam 在 try 外，unconfigured→RuntimeError）；`portfolio/__init__.py` 共用同一 engine；測試 test_price_alert_rules.py 11 項；計數 273→276；skills 27→30 支＋三節（被動規則無主動推播之誠實邊界註）。
- Gate: pytest portfolio＋macro＋contract 1599 passed；ruff clean；lint-imports 13 kept 0 broken。
- 失敗處置: 無。

## Task 4 — price_alert_check（one-shot 掃描＋排程通道）

- Commit: `9aa2a6a`（amend 過；原「99e3909」因 session 中斷遺失——見收尾節⑥）
- Specs consumed: 設計 §2b（plan:280-325；design:83-101）；使用者核准偏離：警示 universe＝enabled 規則即 universe（watchlist 整合留 v2）；scheduler 共享單例 `get_scheduler_service()`；one-shot 留痕不 auto-add job、無主動推播。
- 新增: `bawan/portfolio/alerts.py`（scan_price_alerts：五類 condition、Semaphore(4)、停牌/無報價 skip、volume_spike 近 5 根 K 棒均量；命中寫 pf_risk_alerts，alert_type=price_alert，session_scope(sqlite_immediate=True)＋get_or_create_portfolio）；`bawan/platform/scheduler.py` 加 `get_scheduler_service()`；`portfolio/__init__.py` PriceHistoryAdapter seam＋register_task；計數 276→277。
- Gate: pytest portfolio＋macro＋screening 798 passed；ruff clean。
- 失敗處置: commit 遺失一次（見收尾節⑥）。

## Task 5 — 開放選股純函式層（custom_catalog）

- Commit: `495a01e`
- Specs consumed: 設計 §3a（plan:326-359）；FIELD_CATALOG v1 策展 20 欄（technical 13＋valuation 3＋chips 4，每欄 {label,source,unit,description}）；OPS 封閉六 op 精確比對（`<=` 不妥協）；validate_condition_filter 一層 all/any＋unknown-field 建議＋between [lo,hi] 反向 raise。
- 新增: `bawan/screening/custom_catalog.py`（evaluate_condition：None/缺欄位→False、between 含邊界；matches_filter）；零依賴——不 import 本網域其他模組（import-linter screening 契約不受影響）。
- Gate: pytest test_custom_catalog.py 35 passed；portfolio＋macro＋screening 798 passed；ruff clean；lint-imports 13 kept。
- 失敗處置: 無。

## Task 6 — screening_run_custom（三來源 wiring 工具）

- Commit: `3d07f7c`
- Specs consumed: 設計 §3b（plan:360-397；design:102-122）；三來源（technical/valuation/chips 欄位快照優先、缺快照重算補）；移植契約紅線全守。
- 新增: `bawan/screening/custom_service.py`（三來源 orchestration）＋`bawan/screening/tools.py` screening_run_custom 工具殼＋`__init__.py` wiring；測試 test_custom_service.py＋test_custom_service_contract.py；計數 277→278；skills 索引 16→17／30→31＋`### screening_run_custom` 節。
- Gate: pytest screening＋macro 綠；ruff clean；lint-imports 13 kept 0 broken。
- 失敗處置: 無。

## Task 7 — 全量回歸＋檔案同步＋wagui 收尾

- Gate 全錄:
  - 全量: `PATH="$PWD/.venv/bin:$PATH" pytest -q` → **3692 passed, 223 deselected, 1 xfailed**（231.93s；macro 計數斷言 278 綠）。
  - `ruff check bawan/ tests/` → clean；`lint-imports` → **13 kept, 0 broken**。
  - facts 重掃（scanRepo repoRoot=/…/works/stock，incremental）→ facts.json 7202 facts。
  - coverage（kind: function）→ denominator **6533** / covered **707**（P1 基準 6291/713；差異來自 facts 行號些微變動＋新檔 function facts 未被既有節引用——屬預期）。
  - `wagui_wg_verify_citations`（P2 8 nodes）→ **8/8 verified** ✓；sample=3 複驗亦過。
  - `checkDrift`（791 nodes／1335 citations，repoRoot=stock）→ clean 713、drift 622（missing 77／changed 359／moved 186）。判讀：全為既存 2026-12-15 mining 舊節點行號漂移＋.md/整檔層級 citation 的「missing」假陽性（facts.json 只含 tree-sitter 函式 facts）——與 P1 收尾同型；P2 8 nodes 的 .md citation 假陽性 10 條、整檔 impl-note「changed」8 條，皆非真實程式碼漂移。既有真實 drift 例：`bawan.backtest.reporting.heatmap-figure`（reporting.py:173-182 digest_mismatch，P2 未動該檔）。
- 檔案同步: `docs/FEATURE-MAP.md`、`docs/design/FEATURE-MAP.md`、`skills/bawan-mcp.md`（§10 16→17、§11 30→31、型錄表＋五 new tool 節；全檔工具數 278 一致）。
- wagui store（只經 `wagui_wg_spec_*` API；root `.wagui/stores/bawan/`，sourceRoot=/…/works/stock）:
  - 新增 4 requirement nodes（status: under_review）: `bawan.market-data.river-chart-tool`、`bawan.market-data.health-check-tool`、`bawan.portfolio.price-alert-tool`、`bawan.screening.custom-catalog-tool`。
  - 新增 4 impl-note nodes（sources＝實作檔案、edges related_to requirement）: `*.impl-1` ×4。
  - id 慣例: regex 不許底線→`market_data` 網域名寫為 `market-data`。
  - 規格矛盾: 無（實作中發現之偏離——警示 universe、scheduler 單例——均經使用者核准後落地並記入 nodes note）。
- 失敗處置:
  1. MCP `wagui_wg_scan`／`wagui_wg_coverage` 對大 store timeout → 改 node 直呼 `packages/core/dist/facts/scan.js scanRepo({repoRoot,…})`／`verify/coverage.js computeCoverage(facts,nodes,{kind:'function'})`；scan 引數名是 `repoRoot`（傳 `root` 會 ENOENT）。
  2. verify_citations 初回全 missing_file → store open 必傳 `sourceRoot=/…/works/stock`（citation path 字首 `bawan-mcp/` 才可解析）。
  3. citation digest 全 mismatch → hand-rolled sed digest 含尾換行、與 node `computeDigest`（\n join 無尾換行）不一致 → 一律以 `verify/digest.js computeDigest(file,start,end)` 重算後 upsert，複驗 8/8。
  4. coverage 初回 covered=0 → facts 以 repoRoot=bawan-mcp 掃描致 paths `bawan/…` 與 citations `bawan-mcp/bawan/…` 字首不一致 → 以 repoRoot=/…/works/stock 重掃（7202 facts）後覆蓋恢復。
  5. specs 存於 `specs/{requirements,design,impl,tests,_meta}/*.md`（YAML frontmatter）而非 specs.json → coverage/drift 計算需自 frontmatter 解析 sources。
  6. commit 遺失 ×2（Task 1 首輪、Task 4「99e3909」）：session 中斷致 work 未落 git → 教訓：**每個 _task 結束必須 `git log` 驗證 commit 存在**，重做前先看 git status。
## Store 對齊修復（2026-12-25，P2 收尾後、入庫前）

- 背景: spec store 自 `stock/.wagui/stores/bawan` 移入 repo 內 `.wagui/stores/bawan/`（specs 入庫、facts 忽略）。P1/P2 演化與文件轉換使既有 2026-12-15 mining 節點之 citation 行號相對於現行程式漂移；入庫前執行完整對齊檢查。
- 方法: 以 `verifyCandidates(nodes, sourceRoot=stock)`＋`checkDrift` 逐項比對全部 791 nodes；漂移項分類（docRecompute 27／movedReanchor 186／changedReanchor 219／changedExact 42／noDrift 7），以 git 歷史比對（mining commits: 2c6d7d0/317cac8/dab975a/a0738fe/d84bc22 等）重錨行號＋digest；7 項無法自動matcher者手動比對歷史內容後錨定。
- 結果: **282 nodes updated、481 citations 重錨、0 problems**；複驗 `verify` 791/791 nodes、**0 failed citations**；EARS 本文不變（僅 sources 行號/digest＋note）。
- 殘留判讀: `checkDrift` 仍報 175 項（missing 74／changed 101）——皆粒度假陽性：citation 為合法子範圍引用、digest 與現行檔匹配（verify 全過），drift 僅比整函式 fact digest。
- 工具注意: `wg_reverse_report` 之 passRate 0.64 為假象——MCP server `openStore(root)` 不傳 sourceRoot，`bawan-mcp/…` citation 路徑解析錯誤；正確基準＝node 腳本 `verifyCandidates(nodes, stock/)`＝0 failures。sourceRoot 未持久化於 store。
- 舊副本 `stock/.wagui/stores/bawan` 已刪除（其他專案 maverick/twsemcp store 不受影響）。
