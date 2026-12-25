---
id: bawan.portfolio.tools-journal
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Portfolio Journal Tools
sources:
  - path: bawan-mcp/bawan/portfolio/tools_journal.py
    startLine: 159
    endLine: 208
    digest: sha256:503320c97da354e76bae3b0da0df214bfc3c5aff53cb3c6b40222d5dbe9cfc41
    certainty: static
  - path: bawan-mcp/bawan/portfolio/tools_journal.py
    startLine: 57
    endLine: 97
    digest: sha256:b255d6e700d1e11688a9f4094a85521d4dc39dd7c85b7ea75d53985bbc480a97
    certainty: static
  - path: bawan-mcp/bawan/portfolio/tools_journal.py
    startLine: 100
    endLine: 118
    digest: sha256:b47fee69646720541df304acc7009125269fb89a1587cb5972f9eb4a80f27431
    certainty: static
  - path: bawan-mcp/bawan/portfolio/tools_journal.py
    startLine: 121
    endLine: 140
    digest: sha256:a0eab1ddb2a1438b66c87807ac111d00fa04502dd61f17716b54b6d92d79a7cb
    certainty: static
  - path: bawan-mcp/bawan/portfolio/tools_journal.py
    startLine: 143
    endLine: 156
    digest: sha256:e034d821de4f92b55c61b6c0ec7a4e7b7522a84ed7d826cbd44c39aea116d39f
    certainty: static
  - path: bawan-mcp/bawan/portfolio/tools_journal.py
    startLine: 38
    endLine: 44
    digest: sha256:9497420412f28a019b5c4b6ad1f40654cbce186ed3b1fd777e87433cb47d9f9b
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
---

WHEN portfolio_get_strategy_performance is invoked with compare=True, THE JOURNAL TOOL LAYER SHALL return every strategy ranked by expectancy descending (mode=comparison, rank and total_trades=win_count+loss_count injected, strategy_tag ignored); WHEN compare is False it SHALL require a strategy_tag (else status=error 'strategy_tag is required when compare is False'), returning single-strategy win/loss/expectancy/profit-factor with total_trades injected and mode=single, or found=False with a 'close some trades with this tag first' message when no data exists; errors become status=error; WHEN portfolio_journal_add_trade is invoked with an entry_date, THE JOURNAL TOOL LAYER SHALL first validate it parses as ISO 8601 (date or datetime), returning a status=error envelope with an example-formatted message when it does not; otherwise it SHALL convert entry_price and shares to Decimal via str() (subcent precision, finite and positive enforced by the service) and record the open trade, naive dates as UTC, returning the _trade_payload; any service exception becomes status=error; WHEN portfolio_journal_close_trade is invoked, THE JOURNAL TOOL LAYER SHALL convert the exit price to Decimal via str() and delegate to JournalService.close_trade, which computes PnL automatically (long: exit-entry, short: entry-exit), multiplies by shares, rounds to cents ROUND_HALF_UP, and recomputes strategy performance for every trade tag; the result is returned via _trade_payload, and any exception becomes status=error; WHEN portfolio_journal_list_trades is invoked, THE JOURNAL TOOL LAYER SHALL delegate to JournalService.list_trades with optional symbol, status (open/closed), and strategy_tag filters plus a default limit of 50, newest entry date first, returning serialized trades and the count under status=success; errors become status=error; WHEN portfolio_journal_review is invoked, THE JOURNAL TOOL LAYER SHALL return the full trade detail — including the side-aware pnl_pct populated only once closed — with found=True and trade_status carrying the open/closed state; WHEN the service finds no entry it SHALL return status=success with found=False and the entry_id; errors become status=error; WHEN no journal_service was configured, THE JOURNAL TOOL LAYER SHALL raise RuntimeError('portfolio.tools: configure(service, journal_service) was not called with a journal_service') instead of serving any journal tool; otherwise return the wired service.

Derives from maverick.maverick.portfolio.tools-journal.portfolio-get-strategy-performance, maverick.maverick.portfolio.tools-journal.portfolio-journal-add-trade, maverick.maverick.portfolio.tools-journal.portfolio-journal-close-trade, maverick.maverick.portfolio.tools-journal.portfolio-journal-list-trades, maverick.maverick.portfolio.tools-journal.portfolio-journal-review, maverick.maverick.portfolio.tools-journal.require-journal-service