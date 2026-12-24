# follow-up B — IF-B1 報告（integration gate 地基）

日期：2026-12-16　執行：native inline（主會話唯一.writer）　依據：`bawan/2026-12-15-bawan-integration-ksection-design.md` §1、`bawan/followup-integration-{impl-map,porting-contract}.md`

## 範圍

IF-B1 = live-drift 整合測試層的地基：`integration` marker、`block_network` fixture 的 integration 豁免、`fetch_or_skip`（含 transient-skip 分類學與 TAIFEX CSV fallback）自 `TWSEMCPServer/tests/helpers.py` 移植 + 離線單元測試。**不含**任何 live 測試本體（IF-B2…IF-B5）。

## 變更

| 檔案 | 內容 |
|------|------|
| `pyproject.toml` | `[tool.pytest.ini_options] markers` 新增第三條目 `"integration: live upstream API test (opt-in; excluded by default)",` |
| `tests/conftest.py` | `block_network` 簽名改 `(monkeypatch, request)`，integration marker 之測試 early-yield（live 層需要真實網路；offline 層維持 hermetic） |
| `tests/integration/__init__.py` | 空檔（使 helpers 可經 `from tests.integration import helpers` 匯入） |
| `tests/integration/helpers.py` | 移植：header（11 行）+ `TAIFEX_OPENAPI_HOST`（:12，== ref :13）+ `_is_taifex_csv_fallback` + `fetch_or_skip`（:14-68 == ref :61-115，byte-identical）。`gateway_or_skip` **未**移植（IF-B2 前不需要，deferred） |
| `tests/integration/test_helpers_unit.py` | 10 支離線測試：5xx→skip、404→raise、ConnectionError→skip、ChunkedEncodingError→skip、JSONDecodeError 空 body→skip／非空 body→raise、TAIFEX CSV-fallback→skip、`_is_taifex_csv_fallback` 三態。以 `_StubClient` + monkeypatch 替換 `TWSEAPIClient`，**不**觸網、**不**掛 integration marker |

移植紀律：extraction region 以程式自 reference 行號切出，`diff` 驗證 byte-identical（`--fix` 後重驗一次）；import 改 absolute pkg 路徑（`from tests.integration import helpers`）；`requests`/`pytest` import 保留（ref 原樣）。

## 關卡結果

| 關卡 | 結果 |
|------|------|
| Diff self-check | `helpers.py:14-68` == `TWSEMCPServer/tests/helpers.py:61-115` **IDENTICAL**；`TAIFEX_OPENAPI_HOST` :12 == :13 **IDENTICAL**（ruff `--fix` 移除 header 一空行後重驗） |
| ruff（變更路徑） | `ruff check tests/integration/ tests/conftest.py` → **All checks passed** |
| 單元測試 | `pytest tests/integration/test_helpers_unit.py -v` → **10 passed** |
| Marker 註冊 | `pytest tests/portfolio/test_service_concurrency.py --collect-only -m integration -W error::PytestUnknownMarkWarning` → 8 collected，**零警告**（marker 已註冊；該檔 8 支 live 測試由 addopts 排除） |
| lint-imports | **11 kept / 0 broken** |
| Full suite | `uv run pytest -q` → **2809 passed / 0 failed / 1 skipped / 8 deselected / 1 xfailed**（2799 + 10 新增；152.6s） |

## 註記

- `gateway_or_skip`（ref :118）與 `fetch_bytes_or_skip`（NDC 二進位下載用）未移植——依 contract Deferred，IF-B2（gateway）與 IF-B3（NDC）需要時再移植並重跑 diff self-check。
- 教訓：`ref[12]` 自帶結尾 `\n`，header 分隔用單一 `\n`；`ruff --fix` 會動行號，任何 fix 後必須重算 extraction region 再 diff。
- Repo-wide `ruff check tests/` 存在數百個**既有** lint 問題（tests/unit/test_mops_*、test_taifex_* 等，UP035/UP006/FURB157/I001 類）——非本任務範圍，未觸碰。

Commit：見 git log（`test(integration): IF-B1 foundation — integration marker, scoped block_network, fetch_or_skip port + unit tests`）。