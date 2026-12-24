# Pre-screen report — bawan.analyst review queue（2026-12-24）

- Store: `/home/sensei/works/stock/bawan-mcp/.wagui/stores/bawan`（sourceRoot `/home/sensei/works/stock`；775 nodes，6559 facts）
- Queue: `under_review` 6 節點（3 requirement＋3 impl-note），全部屬法人預估共識功能（commits 19c1e65／9205f93／56c6900，已合併 main＝0c2c284）
- 引用驗證：本 session `verify_citations` 6/6 verified（全部 digest 與現行檔案比對通過）
- 測試證據：tests/analyst/（client 8＋tools＋audit 6）全綠；contract/macro 計數連動修正；全量回歸 3463 passed（5 個 import-contracts 失敗屬 PATH 環境問題，加 `.venv/bin` 後全綠）
- 覆蓋率：analyst 相關 facts 24/32（缺口＝8 個小 helper＋已補引用的 dataclass 區塊；`wg_coverage` 工具的 module filter 因 facts 無 module 欄位回 0，改手動計算）
- 人類決定：用戶指示「wg-spec 流程逐項 confirm」（chat 2026-12-24）
- 備註：本 repo `.wagui/` 受 gitignore（store 不進 git）；本報告路徑 `spike/` 未被 ignore，可提交

## 逐項審查

### 1. bawan.analyst.consensus（requirement／event／confidence 0.9）
- 引用：plan 1-308（sha256:00c4ba15…）、design 1-147（sha256:74406f11…）
- 證據摘錄：設計案 D1-D6（工具面 bawan/analyst、來源 yahoo_analyst、代號解析 .TW→404→.TWO fallback 嚴禁去字母、輸出 Decimal、測試分層）；實測驗證記錄（2330.TW 35 人／3529.TWO 7 人／00713B≠00713）
- 建議：**confirm** — 用戶批准的设计案＋實測 fixture 佐證，引用 digest 驗證通過

### 2. bawan.analyst.coverage-audit（requirement／event／confidence 0.85）
- 引用：plan 1-308（同上）
- 證據摘錄：plan Task 3（watchlist 覆蓋盤點腳本需求）；實作 tests/analyst/test_audit.py 6 綠
- 建議：**confirm** — 需求與實作一致（audit_symbols：None→miss、<5 人→thin），引用驗證通過

### 3. bawan.analyst.source-tag（requirement／ubiquitous／technical／confidence 0.9）
- 引用：plan 1-308（同上）
- 證據摘錄：設計 D5（show_only_sources 獨立 bucket）；registry.py SOURCES 加 yahoo＋SOURCE_TAGS 加 bawan.analyst；contract 測試 eleven→twelve、macro 總數 266→267
- 建議：**confirm** — 與 registry 慣例一致（bawan.factor 空 tag 先例），連動測試已修正且全綠

### 4. bawan.analyst.impl-consensus（impl-note／confidence 0.9）
- 引用：client.py 56-92／116-125／128-183／195-289＋tools.py 45-93／96-106／109-121＋__init__.py 21-25（8 段全部 digest 驗證）
- 證據摘錄：`resolve_symbol`（_resolved 快取、.TW 優先 fallback）、`YahooAnalystClient`（cookie+crumb handshake cache_ttl=0、quoteSummary cache_ttl=86400、非 JSON 重 handshake 一次後抛 UpstreamFormatError、404 靠 body error.code）、`parse_consensus`（Decimal 全程、缺欄位 None）、`format_consensus`／`register_tools`（READ_ONLY、yahoo tag）
- 建議：**confirm** — satisfies consensus；程式碼與引用範圍一致，測試綠

### 5. bawan.analyst.impl-audit（impl-note／confidence 0.9）
- 引用：audit.py 32-43／53-115／118-137／148-172／175-203（5 段全部 digest 驗證）
- 證據摘錄：AuditRow（frozen dataclass）、collect_watchlist_symbols（排序去重、缺檔抛中文錯誤）、audit_symbols（例外→miss 附註記）、format_audit_report（繁體中文彙總）、main（--watchlist/--json CLI）
- 建議：**confirm** — satisfies coverage-audit；與 plan Task 3 規格一致

### 6. bawan.analyst.impl-source-tag（impl-note／confidence 0.9）
- 引用：registry.py 55-56／87-88（2 段 digest 驗證）
- 證據摘錄：`"yahoo": "Yahoo 奇摩股市（Yahoo Finance）"`＋`"bawan.analyst": frozenset({"yahoo"})`
- 建議：**confirm** — satisfies source-tag；diff 極小且與設計 D5 一致

## 結論
6/6 建議 confirm。無 needs-edit／reject／delete 項目。