---
id: bawan.marketdata.company-esg
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Company ESG Profiles
sources:
  - path: bawan-mcp/bawan/market_data/company/esg.py
    startLine: 27
    endLine: 47
    digest: sha256:fa47bddf093012033494665212b9ca776497773dd40794a938b5810f290da051
    certainty: static
  - path: bawan-mcp/bawan/market_data/company/esg.py
    startLine: 61
    endLine: 155
    digest: sha256:4edb543283226ef4672d27eaebdef237a737478d6523c77521862af0c642939c
    certainty: static
  - path: bawan-mcp/bawan/market_data/company/esg.py
    startLine: 61
    endLine: 155
    digest: sha256:4edb543283226ef4672d27eaebdef237a737478d6523c77521862af0c642939c
    certainty: static
  - path: bawan-mcp/bawan/market_data/company/esg.py
    startLine: 61
    endLine: 155
    digest: sha256:4edb543283226ef4672d27eaebdef237a737478d6523c77521862af0c642939c
    certainty: static
edges: []
review:
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN a caller requests listed companies that reported losses from anticompetitive litigation, THE BAWAN SERVER SHALL fetch the ESG disclosure dataset, filter out records with zero or N/A loss amounts, and RETURN a formatted list of the remaining companies or a message stating that no company reported such losses; WHEN a caller requests listed companies that reported inclusive finance activity, THE BAWAN SERVER SHALL fetch the ESG disclosure dataset, filter out records whose small-business/community loan counts, loan balances, and financial-education participant counts are zero or N/A, and RETURN a formatted report of the remaining companies or a no-data message; WHEN a caller requests listed companies that reported refineries located in populated areas, THE BAWAN SERVER SHALL fetch the ESG disclosure dataset, filter out records with zero or N/A refinery counts, and RETURN a formatted list of the remaining companies or a message stating that no company reported such refineries; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the company ESG tool suite (governance, climate, risk, supply chain, and other ESG disclosures) via the company tool factory and define the cross-company ESG query tools, using an injected API client or a singleton API client.

Derives from twsemcp.tools.company.esg.get-companies-with-anticompetitive-losses, twsemcp.tools.company.esg.get-companies-with-inclusive-finance-data, twsemcp.tools.company.esg.get-companies-with-refineries-in-populated-areas, twsemcp.tools.company.esg.register-tools