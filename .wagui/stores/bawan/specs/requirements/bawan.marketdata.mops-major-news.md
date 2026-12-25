---
id: bawan.marketdata.mops-major-news
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: MOPS Major News
sources:
  - path: bawan-mcp/bawan/sources/mops/major_news.py
    startLine: 73
    endLine: 80
    digest: sha256:28b9ff23749eeea186c7535b0934ccd37b4de764f2332606f2f96c113282eb12
    certainty: static
  - path: bawan-mcp/bawan/sources/mops/major_news.py
    startLine: 103
    endLine: 111
    digest: sha256:cbfc6d65ecc30ac41db14c28b5247d59d5161836c306779082fb2c4c8cfe9e1b
    certainty: static
  - path: bawan-mcp/bawan/sources/mops/major_news.py
    startLine: 114
    endLine: 118
    digest: sha256:b8b4fc8e613e66513d4238018e34175f6fbba6b7cdf046b2d3c6bd9060bde9f0
    certainty: static
  - path: bawan-mcp/bawan/sources/mops/major_news.py
    startLine: 121
    endLine: 138
    digest: sha256:7a735320e45f1678276217188b6bfac4e0ca1aa8e73cd50625dd7654c00a4823
    certainty: static
  - path: bawan-mcp/bawan/market_data/mops/major_news.py
    startLine: 113
    endLine: 131
    digest: sha256:23bc6b71418a0b94169faae37cbe286936df464cad58ca69f625f323299478e2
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

WHEN a MOPS news reply is read, THE BAWAN SERVER SHALL flatten its titles, locate the required columns by name and return the column map with the rows, raising UpstreamFormatError when a required column is missing or a row's width does not match the titles; WHEN a caller requests a company's announcements for a ROC year, THE BAWAN SERVER SHALL POST MOPS t05st01 and RETURN the CompanyNews — the company name and every announcement in MOPS's order — or None when MOPS has none; changed titles raise UpstreamFormatError; WHEN a caller requests every announcement MOPS lists for a day (YYYYMMDD), THE BAWAN SERVER SHALL split the date into ROC year, month and day, POST MOPS t05st02 and RETURN the announcements, or an empty list when there are none; WHEN a caller follows an announcement's full-text link, THE BAWAN SERVER SHALL POST the link's api name and parameters and RETURN the AnnouncementDetail — date, time, spokesperson and title, subject, clause, fact date and the 說明 text — or None when MOPS has none; changed titles raise UpstreamFormatError; WHEN a caller queries major information (重大訊息) with an optional company code, date, year, market filter, limit and offset, THE BAWAN SERVER SHALL list that company's yearly announcements newest-first with full text when a code is given, or the whole market's announcement subjects for a day when no code is given.

Derives from twsemcp.sources.mops.major-news.columns, twsemcp.sources.mops.major-news.company-news, twsemcp.sources.mops.major-news.market-news, twsemcp.sources.mops.major-news.news-detail, twsemcp.tools.mops.major-news.get-company-major-news