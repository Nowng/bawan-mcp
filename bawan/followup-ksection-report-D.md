# KF-D task report — K-section remainder: ESG ×19 + financials ×1 + broker ×9 (182 → 211 tools)

Date: 2026-12-16. Task: K-section remainder batch KF-D.
Executor: orchestrator inline (native, sole writer). Scope rulings: user「準進」(KF-D 執行授權) plus
the earlier Q1–Q3 confirm-gate rulings (ESG-19 / financials-1 / broker-9 spec nodes).
Plan: `stock/bawan/2026-12-16-bawan-ksection-remainder-plan.md`.

## 0. Scope correction (runtime enumeration over the old KF-C note)
The stale KF-C blockquote in `stock/bawan/FEATURE-MAP.md` claimed 8/9 K-section families stayed
unported. Runtime tool-name enumeration (`/tmp/enum_tools.py` against reference registry JSON)
proved otherwise: **8/9 families were already ported** during P2a–D/P3/P4 (family table recorded in
the plan doc). The only true gaps were: ESG remainder 19 (P2a conflict-#1 deferral),
financials t187ap31_L ×1, broker ×9 (family had zero prior mentions anywhere), plus the two
standing exclusions. FEATURE-MAP corrected in Task 7.

## 1. Spec nodes + human confirm gate (Task 1) ✓
Three spec nodes created spec-first, citations verified 3/3 passRate 1.0, confirmed by sensei:

| node | source | tools |
|------|--------|-------|
| `bawan.marketdata.company-esg-remainder-batch` | `TWSEMCPServer/tools/company/esg.py:9-50` | 19 (SIMPLE_ESG_TOOLS remainder incl. L_20/L_17/L_15) |
| `bawan.marketdata.company-financials-supervisor-acknowledgment` | `TWSEMCPServer/tools/company/financials.py` (t187ap31_L entry) | 1 |
| `bawan.marketdata.broker-tools-batch` | `TWSEMCPServer/tools/broker.py:9-70` | 9 (BROKER_TOOLS) |

## 2. Ports (Tasks 2–5) ✓ — all byte-verbatim from reference
| commit | deliverable |
|--------|-------------|
| `317cac8` | ESG ×19 → `bawan/market_data/company/esg.py` `EXTRA_COMPANY_TOOLS` (verbatim ref `esg.py:12-49`; only list-name line differs: SIMPLE_ESG_TOOLS → EXTRA_COMPANY_TOOLS) |
| `88af4e3` | ESG KF-D2 behaviour tests (P3E pattern, scripted server) |
| `3adf6dd` | financials ×1 (t187ap31_L) → `bawan/market_data/company/financials.py` `EXTRA_COMPANY_TOOLS` |
| `e12367f` | citation fix in financials.py comment → correct spec node id |
| `45f0ff2` | broker ×9 → new `bawan/market_data/market/broker.py` `BROKER_TOOLS` (verbatim ref `broker.py:9-70`; registered via module-level list) |
| `1aa8867` | integration smoke (Task 6, §4) |

Fidelity re-diff (difflib, Task 7): ESG / financials / broker entry **bodies identical to
reference** — only diffs are the list-name line, the module docstring/import preamble, and entries
that already lived elsewhere in bawan from earlier phases (L_9 in P3E_COMPANY_TOOLS; ap15/ap16/ap17
in financials.py:46-50). No reformatting anywhere (verbatim marker comment retained).

## 3. Tool-count probe ✓ — 182 → 211, build_server() zero-warning
Probe: `from bawan.platform.server import build_server` with `warnings.simplefilter("error")`,
`len(await server.list_tools())`.

```
build_server() warnings: 0
total tools: 211   (182 + 29 ✓)
ESG remainder names: all 19 present
broker names: all 9 present
```

Reference coverage after KF-D: **165/177** tools. Remaining gap 12 = basic_info ×11
(P2a conflict-#1 deferral, standing) + `get_block_trades_daily` ×1 (m10825「2」exclusion, standing).

## 4. Integration smoke (Task 6) ✓ — 28/28 live green
`tests/integration/test_company_esg.py` (19, IF-B2 pattern: fetch_data, skip-if-empty, row-shape
assert, 2330 presence check) + `tests/integration/test_broker.py` (9, reachability+shape; broker
tools use the multiline formatter, not hardcoded fields).

```
pytest -m integration tests/integration/test_company_esg.py tests/integration/test_broker.py -q
28 passed in 15.23s
```

All 28 endpoints reachable list-of-dicts on live probe (ESG L_1–L_20 families n=687–1074 rows;
broker t187ap01/18/19/20/21, OpenData_BRK01/02, secRegData, brokerList n=1–48,685 rows).

### Live drift findings (RECORD ONLY — port is byte-identical; drift is reference-identical)
- **t187ap01** (券商負責人): live fields 主辦會計/內部稽核/內部稽核-模型管理/公司治理人員 differ from
  the ref formatter's 職位/合計/受託買賣/自行買賣 → renders all N/A live.
- **t187ap18** (證券商申報): live keys 交割專戶帳號/交割金融機構/代辦交割證券商(證券IB)代號/備註 differ
  from formatter fields 券商(證券IB)簡稱/證券代號/設立日期.
Per STOP rule「記錄為 drift、不粉飾」— no silent fix of a verbatim port.

## 5. Full gate (Task 7) ✓
```
default suite: 2889 passed, 1 skipped, 221 deselected, 1 xfailed (188.25s)  exit=0
contract-file gate: test_company_esg.py + test_company_financials.py + test_broker.py → 90 passed
lint-imports: Contracts: 11 kept, 0 broken
```
`uv run` on PATH (5 import-contract tests). Ruff: changed paths clean; the two pre-existing style
notes inside verbatim blocks (module docstring line 5, comment line 44) were left untouched —
reformatting would break byte-fidelity.

## 6. FEATURE-MAP + ledger ✓
- `stock/bawan/FEATURE-MAP.md` §K: stale KF-C blockquote sentence replaced with a 2026-12-16 KF-D
  update paragraph (runtime-enumeration correction, the three additions, 182→211, 28-test smoke,
  residual 12 standing exclusions).
- `stock/bawan/2026-12-15-bawan-p4-ledger.md`: "KF-D — K-section remainder" section appended after
  Follow-up B CLOSED (scope/rulings, commits, gates, drift findings, residual).
- Store closeout notes recorded on the three KF-D spec nodes.

## KF-D chain summary
| task | deliverable | commit(s) |
|------|-------------|-----------|
| KF-D1 | 3 spec nodes, citations 3/3, human confirm (sensei) | store specs (non-git) |
| KF-D2 | ESG ×19 verbatim + behaviour tests | 317cac8 + 88af4e3 |
| KF-D3 | financials t187ap31_L ×1 (+citation fix) | 3adf6dd + e12367f |
| KF-D4 | broker ×9 verbatim (new module) | 45f0ff2 |
| KF-D5 | integration smoke 28 live green | 1aa8867 |
| KF-D6 | FEATURE-MAP fix, probe 211, fidelity re-diff, ledger, report | this report |

=== KF-D CLOSED ===