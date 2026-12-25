---
id: bawan.marketdata.company-basic-info
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Company Basic Info
sources:
  - path: bawan-mcp/bawan/market_data/company/basic_info.py
    startLine: 150
    endLine: 437
    digest: sha256:6c6ef258246a2f01b9d2ec229b842742e17f34fc3274dba5dc528badfa6b2515
    certainty: static
  - path: bawan-mcp/bawan/market_data/company/basic_info.py
    startLine: 127
    endLine: 155
    digest: sha256:eb5e1046ee6fd2fad7079db6ee610d6d7c71320650226b7487bb6c0139faf39c
    certainty: static
  - path: bawan-mcp/bawan/market_data/company/basic_info.py
    startLine: 73
    endLine: 78
    digest: sha256:3d787d4fbf9f4f806554d6b45a1e5ca81ffaeb9846361adc3bfcf24cb83b4a0e
    certainty: static
  - path: bawan-mcp/bawan/market_data/company/basic_info.py
    startLine: 150
    endLine: 437
    digest: sha256:6c6ef258246a2f01b9d2ec229b842742e17f34fc3274dba5dc528badfa6b2515
    certainty: static
  - path: bawan-mcp/bawan/market_data/company/basic_info.py
    startLine: 52
    endLine: 81
    digest: sha256:6b11bc3615a344cfb9793242b8e3c8619324d9abbf2b175db8705e6e3ef81f35
    certainty: static
  - path: bawan-mcp/bawan/market_data/company/basic_info.py
    startLine: 150
    endLine: 437
    digest: sha256:6c6ef258246a2f01b9d2ec229b842742e17f34fc3274dba5dc528badfa6b2515
    certainty: static
  - path: bawan-mcp/bawan/market_data/company/basic_info.py
    startLine: 150
    endLine: 437
    digest: sha256:6c6ef258246a2f01b9d2ec229b842742e17f34fc3274dba5dc528badfa6b2515
    certainty: static
  - path: bawan-mcp/bawan/market_data/company/basic_info.py
    startLine: 150
    endLine: 437
    digest: sha256:6c6ef258246a2f01b9d2ec229b842742e17f34fc3274dba5dc528badfa6b2515
    certainty: static
  - path: bawan-mcp/bawan/market_data/company/basic_info.py
    startLine: 150
    endLine: 437
    digest: sha256:6c6ef258246a2f01b9d2ec229b842742e17f34fc3274dba5dc528badfa6b2515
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

WHEN queried for 營業範圍重大變更, THE TOOL SHALL keep only rows with both 公司代號 and 公司名稱, apply the optional name filter, and return the paginated rows with year/quarter and a truncated change description — or the 查無 message when no row qualifies; WHEN queried for the 民國103年 CSR-report companies, THE TOOL SHALL return the rows with meaningful 公司代號/公司名稱; IF the TWSE-delisted static endpoint errors (302 to its 404) or returns nothing, THEN answer with a fixed notice that the source is gone and suggest recent ESG endpoints or company announcements instead of a generic failure — while other endpoints let exceptions propagate; WHEN queried for 獨立董監事兼任情形, THE TOOL SHALL list each company with such data once, sorted by code, with a header carrying the total and page span plus a more-rows hint — applying the optional name filter (答 with 查無符合 when nothing matches) and returning an out-of-range notice when the offset is past the end; WHEN queried for 董監事持股不足連續達3個月以上, THE TOOL SHALL list every non-empty duration bucket (連續不足達3個月 through 12個月 and 逾1年以上) with its company codes, or return the 查無 message when the source has no data; WHEN queried for 董監事持股不足法定成數, THE TOOL SHALL fetch the summary list, keep only companies whose director or supervisor shortfall is recorded, apply the optional company-name filter, and return the paginated rows — or the 查無 message when the source has no data; WHEN queried for 董監事質權設定占實際持有股數, THE TOOL SHALL group the companies under each 質權比例 bucket that has entries, or return the 查無 message when the source has no data; WHEN given a stock code, THE TOOL SHALL return that company's 股東會公告 with its meaningful fields; IF no row exists for the code, THEN answer 查無, and IF the row lacks meaningful fields, THEN say the announcement data is invalid or incomplete; WHEN queried for 股東會公告, THE TOOL SHALL keep only rows with meaningful 公司代號, 公司名稱, meeting date, and meeting type, apply the optional name filter, and return the paginated announcements — or a 查無有效 message when no row qualifies; WHEN queried for 股東會日期地點電子投票, THE TOOL SHALL keep only rows with meaningful meeting date, location, and e-voting flag, apply the optional name filter, and return the paginated rows — or a 查無有效 message when no row qualifies.

Derives from twsemcp.tools.company.basic-info.get-companies-with-business-scope-changes, twsemcp.tools.company.basic-info.get-companies-with-csr-reports-103, twsemcp.tools.company.basic-info.get-companies-with-independent-directors, twsemcp.tools.company.basic-info.get-company-board-insufficient-shares-consecutive, twsemcp.tools.company.basic-info.get-company-board-insufficient-shares, twsemcp.tools.company.basic-info.get-company-board-pledged-shares, twsemcp.tools.company.basic-info.get-company-shareholder-meeting-announcements-by-code, twsemcp.tools.company.basic-info.get-company-shareholder-meeting-announcements, twsemcp.tools.company.basic-info.get-company-shareholder-meeting-dates