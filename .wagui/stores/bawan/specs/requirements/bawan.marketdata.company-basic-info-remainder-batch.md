---
id: bawan.marketdata.company-basic-info-remainder-batch
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Company Basic Info Remainder — 11 SIMPLE_BASIC_INFO_TOOLS
sources:
  - path: bawan-mcp/bawan/market_data/company/basic_info.py
    startLine: 73
    endLine: 78
    digest: sha256:3d787d4fbf9f4f806554d6b45a1e5ca81ffaeb9846361adc3bfcf24cb83b4a0e
    certainty: static
edges: []
review:
  - at: 2026-12-16
    by: agent
    action: create
    note: "KF-E spec-first: 11 net-new SIMPLE_BASIC_INFO_TOOLS entries (13 minus 2
      P3e-ported), user ruling Q1 全補/Q2 維持預設 (m13652). Execution-discovered
      t187ap08_L name collision flagged OPEN pending gate ruling. Plan
      bawan/2026-12-16-bawan-ksection-remainder-plan.md Task 8."
  - at: 2026-12-16
    by: sensei
    action: transition
    note: "User ruling (×3, latest m13706/m13717): Q1 全補 — port all 11 net-new
      basic_info CompanyToolSpec tools verbatim incl. t187ap08_L (shadowed by
      P3e get_market_disposal_stocks; 1 known duplicate warning documented); Q2
      維持預設 — get_block_trades_daily stays excluded (m10825「2」). Citations
      verified 1/1."
  - at: 2026-12-16
    by: agent
    action: note
    note: "KF-E closeout (2026-12-16, commits 2c6d7d0 + 07af270): 11 CompanyToolSpec
      entries ported verbatim to EXTRA_COMPANY_TOOLS
      (bawan/market_data/company/basic_info.py) + registration tail; TDD RED(24
      failed)→GREEN(69 scoped); fidelity diff vs ref:103-128-minus-P3e ZERO;
      default suite 2912 passed/0 failed (221 deselected, 1 xfailed, 213.65s);
      contract gate 934 passed; probe build_server() warnings=0, 222 tools
      (211+11), 11/11 names present; lint-imports 11 kept/0 broken; ruff delta
      +1 UP006 (container line, KF-C3 precedent, documented). Coverage 165/177 →
      176/177; residual 1 = get_block_trades_daily (m10825「2」exclusion).
      CORRECTION to confirm note: line-by-line verification shows t187ap08_L is
      NOT among the 13 SIMPLE_BASIC_INFO_TOOLS entries (ref:102-129) — it exists
      only as the complex custom tool get_company_board_insufficient_shares
      (ref:147-165), already ported in bawan (basic_info.py:155; integration
      field_dependencies.py:64). Net-new scope = exactly the 11 ported; user
      ruling Q1 全補 satisfied. Report
      bawan-mcp/bawan/followup-ksection-report-E.md; ledger ## KF-E + === KF-E
      CLOSED ===."
  - at: 2026-12-16
    by: agent
    action: create
    note: "KF-E spec-first: 11 net-new SIMPLE_BASIC_INFO_TOOLS entries (13 minus 2
      P3e-ported), user ruling Q1 全補/Q2 維持預設 (m13652). Execution-discovered
      t187ap08_L name collision flagged OPEN pending gate ruling. Plan
      bawan/2026-12-16-bawan-ksection-remainder-plan.md Task 8."
  - at: 2026-12-16
    by: sensei
    action: transition
    note: "User ruling (×3, latest m13706/m13717): Q1 全補 — port all 11 net-new
      basic_info CompanyToolSpec tools verbatim incl. t187ap08_L (shadowed by
      P3e get_market_disposal_stocks; 1 known duplicate warning documented); Q2
      維持預設 — get_block_trades_daily stays excluded (m10825「2」). Citations
      verified 1/1."
  - at: 2026-12-16
    by: agent
    action: note
    note: "KF-E closeout (2026-12-16, commits 2c6d7d0 + 07af270): 11 CompanyToolSpec
      entries ported verbatim to EXTRA_COMPANY_TOOLS
      (bawan/market_data/company/basic_info.py) + registration tail; TDD RED(24
      failed)→GREEN(69 scoped); fidelity diff vs ref:103-128-minus-P3e ZERO;
      default suite 2912 passed/0 failed (221 deselected, 1 xfailed, 213.65s);
      contract gate 934 passed; probe build_server() warnings=0, 222 tools
      (211+11), 11/11 names present; lint-imports 11 kept/0 broken; ruff delta
      +1 UP006 (container line, KF-C3 precedent, documented). Coverage 165/177 →
      176/177; residual 1 = get_block_trades_daily (m10825「2」exclusion).
      CORRECTION to confirm note: line-by-line verification shows t187ap08_L is
      NOT among the 13 SIMPLE_BASIC_INFO_TOOLS entries (ref:102-129) — it exists
      only as the complex custom tool get_company_board_insufficient_shares
      (ref:147-165), already ported in bawan (basic_info.py:155; integration
      field_dependencies.py:64). Net-new scope = exactly the 11 ported; user
      ruling Q1 全補 satisfied. Report
      bawan-mcp/bawan/followup-ksection-report-E.md; ledger ## KF-E + === KF-E
      CLOSED ===."
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

