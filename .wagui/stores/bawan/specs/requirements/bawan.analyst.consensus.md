---
id: bawan.analyst.consensus
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Analyst consensus tool (Yahoo Finance quoteSummary)
sources:
  - path: bawan-mcp/docs/superpowers/plans/2026-12-24-analyst-consensus.md
    startLine: 1
    endLine: 308
    digest: sha256:a823903b1665ff91f5aed3263bb84432ecac46cd99ca44cf70066b1698a89894
    certainty: static
  - path: bawan-mcp/docs/superpowers/specs/2026-12-24-analyst-consensus-design.md
    startLine: 1
    endLine: 147
    digest: sha256:a330925b9175215632e4804e367405a2f71acd479fc6aa3432f5ddf491e7af27
    certainty: static
edges: []
review:
  - at: 2026-12-24
    by: agent
    action: create
    note: "User-requested feature (m00158/m00093): 法人/券商共識 EPS、目標價、評等。Endpoint
      verified live 2026-12-24 (fixtures in tests/fixtures/yahoo_analyst/)."
  - at: 2026-12-24
    by: agent
    action: note
    note: 2026-12-24 用戶批准設計（m00330），並特別指示須先核對 bawan 內部代號與 Yahoo/yfinance
      編碼差異。實測驗證（query1/query2.finance.yahoo.com quoteSummary）：(1) bawan
      內部用裸股票代號（如 "2330"，見 bawan/market_data/history/monthly_yearly.py:34
      docstring）；Yahoo 用 .TW（上市）/.TWO（上櫃）後綴。(2) 裸 4 碼普通股 2330.TW→200；上櫃 3529：.TW
      404、.TWO 200（eMemory）→ .TW 優先 fallback 安全，TW/TWO 代號空間不重疊。(3) 6 碼 ETF
      0050/0056/006208.TW→200。(4) 英數債券 ETF 00713B.TW/00673L.TW→404；關鍵：00713.TW
      是另一檔 ETF（元大高股息低波動）≠00713B——嚴禁去字母後綴，否則拿到錯標的資料。規則已寫入設計 D3 與計劃 Task
      1（resolve_symbol 測試含 00713B 斷言）。404 偵測靠 body JSON error.code=="Not
      Found"（fetch_bytes 不回 status code）。
  - at: 2026-12-24
    by: agent
    action: edit
    note: 引用 digest 刷新：plan/design 文件於實作階段更新（D3 實測驗證版＋任務進度），引用範圍改整檔（plan
      1-308、design 1-147）。
  - at: 2026-12-24
    by: sensei
    action: transition
    note: 用戶指示逐項 confirm（chat 2026-12-24）；pre-screen
      spike/runs/review/bawan-analyst-prescreen-2026-12-24.md §1：引用 digest
      驗證通過、設計案經用戶批准（m00330）、實測 fixture 佐證。
  - at: 2026-12-24
    by: agent
    action: create
    note: "User-requested feature (m00158/m00093): 法人/券商共識 EPS、目標價、評等。Endpoint
      verified live 2026-12-24 (fixtures in tests/fixtures/yahoo_analyst/)."
  - at: 2026-12-24
    by: agent
    action: note
    note: 2026-12-24 用戶批准設計（m00330），並特別指示須先核對 bawan 內部代號與 Yahoo/yfinance
      編碼差異。實測驗證（query1/query2.finance.yahoo.com quoteSummary）：(1) bawan
      內部用裸股票代號（如 "2330"，見 bawan/market_data/history/monthly_yearly.py:34
      docstring）；Yahoo 用 .TW（上市）/.TWO（上櫃）後綴。(2) 裸 4 碼普通股 2330.TW→200；上櫃 3529：.TW
      404、.TWO 200（eMemory）→ .TW 優先 fallback 安全，TW/TWO 代號空間不重疊。(3) 6 碼 ETF
      0050/0056/006208.TW→200。(4) 英數債券 ETF 00713B.TW/00673L.TW→404；關鍵：00713.TW
      是另一檔 ETF（元大高股息低波動）≠00713B——嚴禁去字母後綴，否則拿到錯標的資料。規則已寫入設計 D3 與計劃 Task
      1（resolve_symbol 測試含 00713B 斷言）。404 偵測靠 body JSON error.code=="Not
      Found"（fetch_bytes 不回 status code）。
  - at: 2026-12-24
    by: agent
    action: edit
    note: 引用 digest 刷新：plan/design 文件於實作階段更新（D3 實測驗證版＋任務進度），引用範圍改整檔（plan
      1-308、design 1-147）。
  - at: 2026-12-24
    by: sensei
    action: transition
    note: 用戶指示逐項 confirm（chat 2026-12-24）；pre-screen
      spike/runs/review/bawan-analyst-prescreen-2026-12-24.md §1：引用 digest
      驗證通過、設計案經用戶批准（m00330）、實測 fixture 佐證。
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN get_analyst_consensus is called with a stock symbol, THE ANALYST TOOL SHALL resolve the symbol against Yahoo Finance (bare codes tried as .TW first with .TWO fallback), fetch the quoteSummary consensus (target mean/median/high/low, recommendation key and mean, rating distribution, per-period EPS estimates), and return a Traditional-Chinese summary annotated as a third-party aggregation with a snapshot timestamp, or a Traditional-Chinese error when Yahoo has no coverage for the symbol.