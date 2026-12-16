# KF-E task report — K-section basic_info remainder (11 CompanyToolSpec entries; 211 → 222 tools)

Date: 2026-12-16. Task: K-section remainder batch KF-E.
Executor: orchestrator inline (native, sole writer). Scope ruling: user「Q1 全補。Q2 維持預設」(2026-12-16)
= port ALL 11 remaining `SIMPLE_BASIC_INFO_TOOLS` entries; `get_block_trades_daily` stays excluded
per m10825「2」. Spec node `bawan.marketdata.company-basic-info-remainder-batch`
(source `TWSEMCPServer/tools/company/basic_info.py:102-134`), citations passRate 1.0, confirmed by sensei.
Plan: `stock/bawan/2026-12-16-bawan-ksection-remainder-plan.md` KF-E section.

## 1. Scope verification ✓
Reference bundle `TWSEMCPServer/tools/company/basic_info.py:102-129` (`SIMPLE_BASIC_INFO_TOOLS`)
holds 13 entries. Two were already ported by P3e (`P3E_COMPANY_TOOLS` in
`bawan/market_data/company/basic_info.py`: t187ap03_L `get_company_profile`,
t187ap14_L `get_company_eps_statistics`) → **11 net-new**, zero conflict with P3e/KF-C3.
Correction recorded on the spec node: t187ap08_L is NOT part of the bundle (it exists only as the
custom tool at ref:147-155, ported in an earlier phase); the earlier confirm note's mention of it
was a misrecord, fixed via closeout note.

Ported tools (all `CompanyToolSpec(endpoint, name, desc)` triples — no formatter, no filter):

| endpoint | tool name |
|----------|-----------|
| `/opendata/t187ap02_L` | `get_company_major_shareholders` |
| `/opendata/t187ap12_L` | `get_company_daily_insider_trades_preannounced` |
| `/opendata/t187ap13_L` | `get_company_daily_insider_trades_untransferred` |
| `/opendata/t187ap22_L` | `get_company_sec_regulatory_penalties` |
| `/opendata/t187ap29_A_L` | `get_company_director_compensation` |
| `/opendata/t187ap29_B_L` | `get_company_supervisor_compensation` |
| `/opendata/t187ap29_C_L` | `get_company_consolidated_director_compensation` |
| `/opendata/t187ap29_D_L` | `get_company_consolidated_supervisor_compensation` |
| `/opendata/t187ap23_L` | `get_company_information_disclosure_violations` |
| `/opendata/t187ap03_P` | `get_public_company_profile` |
| `/opendata/t187ap32_L` | `get_company_governance_regulations` |

## 2. TDD port (commit `2c6d7d0`) ✓
- **RED**: `tests/contract/test_company_basic_info.py` +23 tests (bundle shape ×1, representative-field
  renders ×11, empty-data ×11) + rename of the registration-count test → `24 failed, 45 passed` ✓
- **GREEN**: `bawan/market_data/company/basic_info.py` — new `EXTRA_COMPANY_TOOLS` container (11 ×
  `CompanyToolSpec`, verbatim ref:103-128) + registration loop tail in `register_tools()` →
  scoped run `69 passed` ✓
- **Fidelity diff**: reference bundle minus the two P3e entries vs bawan entry lines → **ZERO diff** ✓

## 3. Tool-count probe ✓ — 211 → 222, build_server() zero-warning
Probe: `from bawan.platform.server import build_server` with `warnings.simplefilter("error")`,
`len(await server.list_tools())`.

```
build_server() warnings: 0
total tools: 222   (211 + 11 ✓)
KF-E names: 11/11 present
```

Reference coverage after KF-E: **176/177** tools. Remaining gap 1 = `get_block_trades_daily` ×1
(`/block/BFIAUU_d`, m10825「2」exclusion, standing).

## 4. Full gate ✓
```
default suite: 2912 passed, 1 skipped, 221 deselected, 1 xfailed (213.65s)  exit=0
contract-file gate: tests/contract/ → 934 passed
lint-imports: Contracts: 11 kept, 0 broken
```
Ruff (changed paths): baseline at HEAD was 7 pre-existing errors (basic_info.py ×6: UP035/I001/
UP006 ×3/UP045; test file ×1: I001). Current 8 → delta **+1 UP006** on the new container line
(`EXTRA_COMPANY_TOOLS: List[CompanyToolSpec]`) — same rule and pattern as the three pre-existing
container lines in the file (KF-C3 precedent). `--fix` deliberately NOT run: it would re-sort the
whole import block and rewrite `List`→`list` file-wide, breaking verbatim fidelity of the ported
containers for zero functional gain.

## 5. FEATURE-MAP + ledger ✓
- `stock/bawan/FEATURE-MAP.md` §K: KF-E update paragraph appended (11 ported, 211→222, coverage
  176/177, residual 1 = standing exclusion).
- `stock/bawan/2026-12-15-bawan-p4-ledger.md`: "KF-E — K-section basic_info remainder" section
  appended after KF-D CLOSED.
- Store closeout note recorded on `bawan.marketdata.company-basic-info-remainder-batch`
  (incl. the t187ap08_L correction).

## KF-E chain summary
| task | deliverable | commit(s) |
|------|-------------|-----------|
| KF-E1 | spec node + citations 1.0 + human confirm (sensei「Q1 全補。Q2 維持預設」) | store specs (non-git) |
| KF-E2 | 11 entries verbatim → EXTRA_COMPANY_TOOLS + tests (TDD RED→GREEN) | 2c6d7d0 |
| KF-E3 | FEATURE-MAP, ledger, probe 222, fidelity re-diff, report | this report |

=== KF-E CLOSED ===