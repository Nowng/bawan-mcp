# bawan 反向移植 — 最終收驗報告（Closeout A）

- 日期：2026-12-15
- Store：`/mnt/md0/raid0_home/sensei/works/stock/.wagui/stores/bawan`（sourceRoot `/mnt/md0/raid0_home/sensei/works/stock`）
- 實作 repo：`/mnt/md0/raid0_home/sensei/works/stock/bawan-mcp`（HEAD `3e065e2`，tree clean）
- Ledger：`../../../docs/design/2026-12-12-bawan-p1-platform-ledger.md` → `p2-ledger` → `2026-12-14-bawan-p3-ledger.md` → `2026-12-15-bawan-p4-ledger.md`（含 `=== P4 CLOSED ===`）

## 1. 總結

bawan 反向移植計畫 **P1–P4 全部完成並結案**。規格 store 237 個節點全數 confirmed，
引用忠實度 100%，完整 dossier 已重新匯出，facts/drift/coverage 已用正確工具鏈重驗。

## 2. 最終指標

| 項目 | 結果 | 來源 |
|---|---|---|
| Spec store | 237 nodes（230 requirement + 6 design-decision + 1 impl-note），**全部 confirmed**，unknown 0 | `wg_reverse_report` |
| 引用忠實度 | **237/237 verified，passRate 1.0** | `wg_verify_citations` / reverse_report |
| Facts | **10,344 facts / 1,025 .py 檔**（wagui python extractor 重新生成） | `../../../.wagui/stores/bawan/facts/facts.json` |
| Drift | clean **689** / unverifiable **0** / drift 24 — **24 項全數為工具粒度假陽性，零真實漂移**（見 §4） | `wg_check_drift` |
| Coverage | 689 / 10,344 covered（其餘為未被 spec 引用的參考碼，informational） | `wg_coverage`（store root） |
| Dossier | `bawan/dossier/`（index.html + 44 個 module 檔，237 items，2026-12-15 重匯） | `wg_export_dossier` |
| 測試 | full suite **2,745 passed** / 1 skipped / 8 deselected / 1 xfailed，**0 failed**（~126s） | P4e-E2/F gates |
| 架構契約 | import-linter **11 kept / 0 broken**（8 原有 + 3 R9 research contracts） | `lint-imports` |
| Tool surface | probe **167 tools**（含 `[research]` extra；base 164） | P4e-E1 probe |
| Research providers | Anue（always）+ FinMind（token-gated）+ SearXNG（base_url-gated）+ base 抽象；**Exa 已清除** | P4e ledger |

## 3. 阶段時序（摘要）

- **P1** platform 基礎（ledger `2026-12-12-bawan-p1-platform-*`）
- **P2** marketdata + derivatives（P2a–P2d；ledger `2026-12-12-bawan-p2-ledger.md`）
- **P3** tools/prompts 移植（ledger `2026-12-14-bawan-p3-ledger.md`，`=== P3c/P3d CLOSED ===`；commits e379332…7428597、3df7ba4+20531b7）
- **P4** research + evals（ledger `2026-12-15-bawan-p4-ledger.md`）：
  - P4a types/config/tools skeleton + platform/llm.py
  - P4b research providers/service（Exa 裁決、§7 HOLD）
  - P4c sentiment-index + synthesis-report（`d5f947a`）
  - P4d evals harness（`b827b63` 起；`bawan/evals/{harness,review,jev}.py`）
  - P4e providers trio（A–F，`d12d0a6`→`3e065e2`）：http_async/searxng 逐字、FinMind/Anue authored（契約 §7.1/§7.2，store nodes `bawan.research.provider-finmind`/`provider-anue`）、service provider injection、Exa 移除
  - `=== P4 CLOSED ===`

## 4. Drift 異常 — 根因與修復（本次收驗發現）

**現象**：`wg_check_drift` 最初報「全數 missing / clean 0」。

**根因**（`wagui/packages/core/src/verify/drift.ts:78`）：
1. `facts/facts.json` 是空的（fileCount 0）— 先前 auto-scan 用了預設 tree-sitter **C-family** extractor 掃全 Python repo，產出 0 facts。
2. checkDrift 對「找不到對應 fact 的 citation」直接標 `missing`，**即使檔案存在且 digest 吻合**。
3. 附帶：`SpecStore.open` 不持久化 sourceRoot（`wagui/packages/core/src/store/store.ts:88` `opts.sourceRoot ?? root`），且 `wg_check_drift`/`wg_coverage` 無 sourceRoot 參數 — 依赖 in-process cache，**session 內必須先 `wagui_wg_store_open(root, sourceRoot)`**。

**修復**：用 wagui python extractor manifest（`wagui/extractors/python/extract.py`，stdin `{"repoRoot","files"}`）對 1,025 個 .py 檔（排除 `.venv`/`.git`/`node_modules`/`dist`/`build`/`specs`/`facts`/`.wagui`/`dossier`/`__pycache__`）重新生成 facts.json（10,344 facts）。

**Drift 24 項全為工具粒度假陽性**（verify_citations 237/237 為權威判定）：
- 12 × `.md` citation「missing」— python extractor 不索引 markdown（spec-design、evals-harness、p4e-porting-contract、sentiment-index、synthesis-report、p2-ledger、port-audit 等）。
- 11 × `.py` citation「missing」— 引用的是 `TWSEMCPServer/tools/**` 模組級 `CompanyToolSpec(...)`/`ListToolSpec(...)` 宣告塊，extractor 只產 def/class facts（已逐一核對：被引行確為 spec constructor，檔內其他 facts 正常存在）。
- 1 × `.py`「changed」— `bawan.backtest.ml-adaptive` 引 `maverick-mcp/.../ml/adaptive.py [141,164]`；facts 為 function `[141,161]` + class `[37,276]` overlap → range-alignment 假陽性，內容未變。

**教訓（供後續 run）**：
1. ~~非 C-family repo 必須帶 extractor manifest 跑 `wg_scan`~~ **更正（2026-12-24）**：wagui 預設 registry 已涵蓋 13 種語言（c、cpp、javascript、typescript、**python**、go、java、rust、bash、php、ruby、verilog、perl），Python repo 不需 extractor manifest。當時誤判源自 `wg_scan` 工具描述裡过时的 "tree-sitter (C-family)" 字樣，誤導本 run 以為 Python 需走 manifest 路；修復為更正後的描述 + `wg_scan` 自我回報 `skipped`（extension → 未被任何註冊語言涵蓋的檔案數），factCount 異常偏低時先查 `skipped`。本報告引用的 facts 數字（10,344 facts / 1,025 files）為 2026-12-15 当时值。
2. `wg_coverage` 的 `root` 要傳 **store root**（傳 repo root 會covered 0）。
3. store_open 必帶 `sourceRoot`，citation 路徑才解析得到。
4. `.md` / 宣告塊 citation 在 drift 報表中的「missing」是預期噪音；以 `wg_verify_citations` 為準。

## 5. 交付物索引

- Store：`../../../.wagui/stores/bawan/specs/{requirements,design,impl}/`（237 nodes，Markdown+YAML frontmatter）
- Facts：`../../../.wagui/stores/bawan/facts/facts.json`（10,344 facts / 1,025 files，2026-12-15）
- Dossier：`bawan/dossier/index.html` + `bawan/dossier/dossier/`（44 modules）
- 實作：`bawan-mcp/`（HEAD `3e065e2`）
- 計畫/契約：`../../../docs/design/2026-12-12-bawan-implementation-design.md`、`bawan-mcp/bawan/p4e-porting-contract.md`、各 phase plan/impl-map
- Ledger：p1/p2/p3/p4 四份，P4 以 `=== P4 CLOSED ===` 結尾

## 6. 殘留事項（非阻塞）

- **B — Integration gate（live adapters）**：design `../../../docs/design/2026-12-12-bawan-implementation-design.md:22,:76` 標「另一道門、可選」— 待使用者決定是否執行。
- **C — FEATURE-MAP K-section（twsemcp tools）**：待處理。
- Ruff 容忍項（已裁決記錄於 ledger）：P4a era 6 項 + `service.py:272/347/420` BLE001（繼承自 reference 同類模式）+ `base.py:168` BLE001（§0 禁止修）。