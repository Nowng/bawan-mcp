---
id: bawan.marketdata.trading-market
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Trading Market Notices & Statistics
sources:
  - path: bawan-mcp/bawan/market_data/trading/market.py
    startLine: 113
    endLine: 359
    digest: sha256:bb021234857ad5788b51dbf43f0d635bdacfb2fa20fb099179f5e7fbc97dfac9
    certainty: static
  - path: bawan-mcp/bawan/market_data/trading/market.py
    startLine: 113
    endLine: 359
    digest: sha256:bb021234857ad5788b51dbf43f0d635bdacfb2fa20fb099179f5e7fbc97dfac9
    certainty: static
  - path: bawan-mcp/bawan/market_data/trading/market.py
    startLine: 113
    endLine: 359
    digest: sha256:bb021234857ad5788b51dbf43f0d635bdacfb2fa20fb099179f5e7fbc97dfac9
    certainty: static
  - path: bawan-mcp/bawan/market_data/trading/market.py
    startLine: 113
    endLine: 359
    digest: sha256:bb021234857ad5788b51dbf43f0d635bdacfb2fa20fb099179f5e7fbc97dfac9
    certainty: static
  - path: bawan-mcp/bawan/market_data/trading/market.py
    startLine: 113
    endLine: 359
    digest: sha256:bb021234857ad5788b51dbf43f0d635bdacfb2fa20fb099179f5e7fbc97dfac9
    certainty: static
  - path: bawan-mcp/bawan/market_data/trading/market.py
    startLine: 55
    endLine: 100
    digest: sha256:555497b3aa3a69ff0003bb92393ea3ee59032024d162f45f8a8650261fcde3d8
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

WHEN a caller requests securities flagged for abnormal accumulated announcement counts (optional name filter, limit/offset paging), THE BAWAN SERVER SHALL fetch the notetrans feed, drop records without a code, and RETURN each stock's name, code, and the attention criteria met; IF no valid records exist it SHALL return the no-data message; WHEN a caller requests after-hours (盤後定價) trading results, THE BAWAN SERVER SHALL fetch BFT41U and RETURN either a single stock's detail (trade price, volume/value/transaction when traded, 無成交 status otherwise, plus bid/ask volumes) or the paginated list of traded stocks with price, volume, and value; IF a given code has no record it SHALL say so, IF no stock traded it SHALL report no trades, and IF the feed is empty it SHALL return the no-data message; WHEN a caller requests today's lendable shares for short-selling (limit/offset paging), THE BAWAN SERVER SHALL fetch TWT96U and RETURN separate TWSE-listed and GREDAI-OTC sections listing each stock's available lending volume, sharing one offset across both markets and skipping a section when it has no rows; IF both markets are past their end it SHALL report out-of-range, and IF the feed is empty it SHALL return the no-data message; WHEN a caller requests the market gain/loss securities-count statistics, THE BAWAN SERVER SHALL fetch the twtazu_od dataset and RETURN per category and date the counts of rising (with limit-up), falling (with limit-down), unchanged, no-trade, and no-comparison securities; IF the feed is empty it SHALL return the no-data message; WHEN a caller requests securities announced as notice stocks today (optional name filter, limit/offset paging), THE BAWAN SERVER SHALL fetch the notice feed, drop records without a code, and RETURN each stock's number, name, code, announcement count, date, closing price, P/E ratio, and trading notes; IF no valid records exist it SHALL return the no-data message; WHEN a caller requests the TWSE daily top-20 most-traded securities (optional name filter, limit/offset paging), THE BAWAN SERVER SHALL fetch the MI_INDEX20 report and RETURN each rank's code, volume, trade count, closing price, and signed change with a dated total-count header; IF the feed is empty or no record matches the name filter it SHALL return the corresponding no-data/no-match message, and IF the offset runs past the end it SHALL report out-of-range.

Derives from twsemcp.tools.trading.market.get-abnormal-accumulated-notice-stocks, twsemcp.tools.trading.market.get-after-hours-trading, twsemcp.tools.trading.market.get-daily-securities-lending-volume, twsemcp.tools.trading.market.get-market-gain-loss-statistics, twsemcp.tools.trading.market.get-today-notice-stocks, twsemcp.tools.trading.market.get-top-20-volume-stocks