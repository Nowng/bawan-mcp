#!/usr/bin/env python3
"""Fill empty titles in the per-phase authored drafts.

Strategy (design §2.3 feature-level granularity):
  * derived single-node feature -> the old node's title verbatim (already a good,
    faithful feature title).
  * derived multi-node feature  -> a readable feature-level title: an explicit
    OVERRIDE when the feature slug is generic/cryptic, else the FEATURE-MAP slug
    in Title Case with TW/finance ACRONYM fixes applied.
  * NEW nodes                   -> hand-authored titles (NEW_TITLES below).

Reads  bawan/scripts/inventory-data.json (groups + feature slugs + old titles)
and   bawan/authored/phase<N>-draft.json (fills title in place, keeps everything).
Usage: build-titles.py <phase N> [--apply]   (default = dry-run print)
"""
import json, sys, os
from collections import Counter

STOCK = "/mnt/md0/raid0_home/sensei/works/stock"
INV = os.path.join(STOCK, "bawan/scripts/inventory-data.json")

NEW_TITLES = {
    "bawan.backtest.data-adapter":
        "TW data adapter for the backtest engine (service.fetch-frame)",
    "bawan.screening.value-api":
        "Value-screening API contract (bw_screen_value_*)",
    "bawan.screening.momentum-api":
        "Momentum-screening API contract (bw_screen_momentum_*)",
    "bawan.evals.interface":
        "Agent-eval interface (bawan-bundled)",
    "bawan.research.sentiment-index":
        "TW market sentiment index (self-built)",
    "bawan.research.synthesis-report":
        "LLM research-report synthesis",
    "bawan.evals.harness":
        "Agent-eval harness",
}

# Word-level acronym fixes applied AFTER Title Case (word must match exactly).
ACRONYMS = {
    "Etf": "ETF", "Esg": "ESG", "Nav": "NAV", "Tpex": "TPEx",
    "Taifex": "TAIFEX", "Mops": "MOPS", "Ndc": "NDC", "Otc": "OTC",
    "Ml": "ML", "Api": "API", "Db": "DB", "Llm": "LLM", "Oi": "OI",
    "Pmi": "PMI", "Nmi": "NMI", "Searxng": "SearXNG", "Roe": "ROE",
    "Eps": "EPS", "Div": "DIV", "Yld": "YLD", "KbIs": "KBIs",
}

# Explicit titles for multi-node features whose slug is generic or cryptic.
OVERRIDE = {
    # backtest
    "bawan.backtest.analysis": "Backtest Analysis",
    "bawan.backtest.engine": "Backtest Engine",
    "bawan.backtest.service": "Backtest Service",
    "bawan.backtest.service-ml": "Backtest ML Service",
    "bawan.backtest.service-support": "Backtest Service Support",
    "bawan.backtest.signals": "Backtest Signal Generation",
    "bawan.backtest.tools": "Backtest Tools",
    "bawan.backtest.tools-ml": "Backtest ML Tools",
    # chips
    "bawan.chips.institutional": "Institutional Investor Detail",
    # derivatives
    "bawan.derivatives.intraday": "Futures Intraday Bars",
    "bawan.derivatives.margin": "Futures & Options Margins",
    # evals
    "bawan.evals.jev": "Jev LLM Judge",
    "bawan.evals.judge": "Trace Judge",
    "bawan.evals.seed": "Eval Case Database Seed",
    # marketdata
    "bawan.marketdata.bwibbu-valuation": "Market Valuation Ratios",
    "bawan.marketdata.company-esg": "Company ESG Profiles",
    "bawan.marketdata.exright-day-trading-indices":
        "Ex-Rights, Day-Trading & Index Board",
    "bawan.marketdata.macro-ndc-indicators": "Macro NDC Indicators",
    "bawan.marketdata.mi-index": "Market Index Board",
    "bawan.marketdata.otc-history": "OTC Daily History & Flows",
    "bawan.marketdata.otc-valuation-holdings":
        "OTC Valuation & Foreign Holdings",
    "bawan.marketdata.other-tools": "Other Market Data Tools",
    "bawan.marketdata.sitca-client": "SITCA Fund Holdings Client",
    "bawan.marketdata.stock-monthly-yearly-history":
        "Stock Monthly & Yearly History",
    "bawan.marketdata.tpex-etf": "TPEx ETF Specifications",
    "bawan.marketdata.trading-market": "Trading Market Notices & Statistics",
    "bawan.marketdata.warrants": "Warrant Data",
    # platform
    "bawan.platform.api-client": "API Client",
    "bawan.platform.cache": "Cache Tiers",
    "bawan.platform.config": "Platform Configuration",
    "bawan.platform.db": "Database Layer",
    "bawan.platform.deadline": "Deadline Budgeting",
    "bawan.platform.formatters": "Response Formatters",
    "bawan.platform.llm": "LLM Settings",
    "bawan.platform.serde": "Serialization Cascade",
    "bawan.platform.telemetry": "Telemetry & Logging",
    # portfolio
    "bawan.portfolio.analysis": "Portfolio Analysis",
    "bawan.portfolio.data": "Portfolio Data",
    "bawan.portfolio.journal": "Trade Journal",
    "bawan.portfolio.ledger": "Position Ledger",
    "bawan.portfolio.risk": "Risk Management",
    "bawan.portfolio.service": "Portfolio Service",
    "bawan.portfolio.service-journal": "Portfolio Journal Service",
    "bawan.portfolio.service-risk": "Portfolio Risk Service",
    "bawan.portfolio.service-watchlist": "Portfolio Watchlist Service",
    "bawan.portfolio.tools": "Portfolio Tools",
    "bawan.portfolio.tools-journal": "Portfolio Journal Tools",
    "bawan.portfolio.watchlist": "Watchlist Management",
    # prompts
    "bawan.prompts.registry": "Prompt Registry",
    # research
    "bawan.research.analyzer": "Research Analyzer",
    "bawan.research.graph": "Research Graph",
    "bawan.research.provider-exa": "Exa Search Provider",
    "bawan.research.provider-searxng": "SearXNG Search Provider",
    "bawan.research.providers-base": "Research Providers Base",
    "bawan.research.scoring": "Research Scoring",
    "bawan.research.service": "Research Service",
    "bawan.research.service-support": "Research Service Support",
    "bawan.research.subagents": "Research Subagents",
    "bawan.research.synthesis": "Research Synthesis",
    "bawan.research.tools": "Research Tools",
    # screening
    "bawan.screening.data": "Screening Snapshots",
    "bawan.screening.screens": "Screening Rubrics",
    "bawan.screening.service": "Screening Service",
    "bawan.screening.tools": "Screening Tools",
    # technical
    "bawan.technical.analysis": "Technical Analysis",
    "bawan.technical.config": "Technical Config",
    "bawan.technical.indicators": "Technical Indicators",
    "bawan.technical.indicators-ext": "Extended Technical Indicators",
    "bawan.technical.service": "Technical Analysis Service",
    "bawan.technical.tool-surface": "Technical Tool Surface",
}


def title_case(slug):
    return " ".join(w.capitalize() for w in slug.replace("-", " ").split())


def fix_acronyms(title):
    parts = title.split()
    return " ".join(ACRONYMS.get(p, p) for p in parts)


def multi_title(nid, slug):
    if nid in OVERRIDE:
        return OVERRIDE[nid]
    return fix_acronyms(title_case(slug))


def main():
    phase = sys.argv[1]
    apply = "--apply" in sys.argv
    inv = json.load(open(INV, encoding="utf-8"))
    groups = inv["groups"]
    draft_path = os.path.join(STOCK, f"bawan/authored/phase{phase}-draft.json")
    draft = json.load(open(draft_path, encoding="utf-8"))

    changed = []
    for nid, v in draft.items():
        if v.get("title"):
            continue  # already has a title
        if nid in NEW_TITLES:
            v["title"] = NEW_TITLES[nid]
            changed.append((nid, v["title"], "new"))
            continue
        g = groups.get(nid)
        if not g:
            changed.append((nid, "??MISSING??", "no-group"))
            continue
        nodes = g["nodes"]
        if len(nodes) == 1:
            v["title"] = nodes[0][2]  # old title verbatim
            changed.append((nid, v["title"], "single"))
        else:
            v["title"] = multi_title(nid, g["feature"])
            changed.append((nid, v["title"], "multi"))

    if apply:
        json.dump(draft, open(draft_path, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)

    kinds = Counter(c[2] for c in changed)
    print(f"phase {phase}: filled {len(changed)} titles {dict(kinds)} "
          f"({'APPLIED' if apply else 'DRY-RUN'})")
    for nid, title, kind in changed:
        print(f"  [{kind:7}] {nid}  ->  {title}")
    missing = [c for c in changed if c[2] == "no-group"]
    if missing:
        print("WARNING missing groups:", missing, file=sys.stderr)


if __name__ == "__main__":
    main()
