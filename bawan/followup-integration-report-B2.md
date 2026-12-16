# follow-up B — IF-B2 報告（第一個 family：TWSE openapi live drift）

日期：2026-12-16　執行：native inline（主会话唯一.writer）　依據：`bawan/2026-12-15-bawan-integration-ksection-design.md` §4、`bawan/followup-integration-impl-map.md` §3 family #1

## 範圍

IF-B2 = integration gate 的第一個 live family：TWSE openapi（`openapi.twse.com.tw`）。含 `gateway_or_skip` 移植（IF-B1 deferred 項）、欄位依賴對照表移植、56 支 endpoint 欄位存在性測試 + 8 支 gateway 結構測試，全部 @pytest.mark.integration、預設跑線排除。

## 變更

| 檔案 | 內容 |
|------|------|
| `tests/integration/conftest.py` | 僅 docstring（marker 豁免在根 `tests/conftest.py`，IF-B1 已做；env-gate fixture 留 IF-B4） |
| `tests/integration/field_dependencies.py` | 移植 ref `tests/contract/tool_field_dependencies.py:1-118`：3 行 attribution header + 全部對照表資料 **verbatim**；唯一改動 = ruff gate 要求之型別標註現代化（移除 `from typing import Dict, List`、`Dict[str, List[str]]` → `dict[str, list[str]]`），語義等價 |
| `tests/integration/helpers.py` | 補移植 `gateway_or_skip`（:71-87 == ref `tests/helpers.py:118-134`，byte-identical）； transient 分類學（5xx／ConnectionError／ChunkedEncodingError → skip，其餘 propagate — `UpstreamFormatError` 正是契約測試要抓的介面變更） |
| `tests/integration/test_twse_openapi.py` | header（2 行 attribution + ref docstring verbatim）+ imports（4 個 gateway 由 `bawan.sources.twse.*`  absolute 路徑）+ `pytestmark = pytest.mark.integration` + 56 支 parametrize 欄位測試（ref `test_api_schemas.py:16-39`，唯一適配線：`data = TWSEAPIClient.get_instance().fetch_data(endpoint)`）+ ref `test_history_api.py:12-91` **verbatim**（FIXED_DATE="20250103"、FIXED_STOCK="2330"、4 個 gateway 測試類別） |

## 關卡結果

| 關卡 | 結果 |
|------|------|
| Diff self-check | test body（port 尾段 == ref :12-91）**IDENTICAL**；`gateway_or_skip`（:71-87 == ref :118-134）**IDENTICAL**；對照表 diff 僅 3 行（typing import + 標註，見上） |
| ruff（變更路徑） | `ruff check tests/integration/` → **All checks passed** |
| **Live 跑線** | `pytest tests/integration/test_twse_openapi.py -m integration -v` → **64 passed in 36.57s**（56 欄位測試 + 8 gateway 測試，**零 skip、零 drift**；TWSE openapi 全數回應正常） |
| lint-imports | **11 kept / 0 broken** |
| Full suite（預設） | `uv run pytest -q` → **2809 passed / 0 failed / 1 skipped / 72 deselected / 1 xfailed**（153.2s；deselected 8→72 = 新增 64 支 integration 測試被預設排除，block_network 完好） |

## 註記

- **ruff 設定差異（本 block 的教訓）**：bawan `[tool.ruff]` 僅 `line-length=100`／`py312`，而 uv 的 ruff 0.17.1 預設 selection 會標 UP006/UP035/I001；ref 專案的 gate 明確只選 `E4,E7,E9,F,B`（其 pyproject 註解：「Rules that catch bugs, not style」）。我先動機性跑了 `ruff format`，把 verbatim 區的 assert 折行與 helpers 空行都動了、破壞 byte-identity —— 已 `git checkout` + 重新 extraction 還原，最終只對 `field_dependencies.py` 跑 `check --fix`（5 個 UP/I001 全在該檔），**不跑** `ruff format`（非 gate 項目；ref 哲學 = bugs not style）。已 commit 的 `test_helpers_unit.py` 也被 format 碰過（純折行）—— 一併 revert，不 commit 純 format churn。
- 欄位測試直接呼叫 `fetch_data`（忠實於 ref `test_api_schemas.py`）：connection error 會 error 而非 skip；gateway 測試走 `gateway_or_skip`，transient 才 skip。兩層語意不同是 ref 原樣。
- connectivity 預檢：`curl openapi.twse.com.tw/v1/exchangeReport/BWIBBU_d` → HTTP 200 / 0.18s。
- 下一步 IF-B3：families #2–#10（TWSE site/TPEx/MOPS/MIS/TDCC/NDC/CBC/SITCA/TAIFEX），NDC 二進位下載需補 `fetch_bytes_or_skip`（ref :135+）。

Commit：見 git log（`test(integration): IF-B2 TWSE openapi live drift tests — gateway_or_skip + field map port, 64 live checks green`）。
