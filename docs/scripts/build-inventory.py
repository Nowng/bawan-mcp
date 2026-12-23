#!/usr/bin/env python3
"""Build bawan/docs/node-inventory.md from the 739 functional old nodes.
Maps each old module-prefix to a bawan node (granularity A: feature-level).
Excludes A8 (US/global) + I8 (dev-tools). Adds design/contract nodes.
Usage: python3 build-inventory.py  (reads /tmp/bawan-functional.json)
"""
import json, re, collections, sys

D = json.load(open('/tmp/bawan-functional.json'))

def parse_srcs(fmraw):
    lines = fmraw.split('\n'); srcs = []; in_src = False; cur = None
    for ln in lines:
        if re.match(r'^sources:\s*$', ln): in_src = True; continue
        if in_src:
            if ln and not ln[0].isspace(): in_src = False; continue
            m = re.match(r'^\s*-\s*path:\s*(.+?)\s*$', ln)
            if m: cur = {'path': m.group(1)}; srcs.append(cur); continue
            m = re.match(r'^\s+(startLine|endLine|digest|certainty):\s*(.+?)\s*$', ln)
            if m and cur is not None: cur[m.group(1)] = m.group(2)
    return srcs

def rel_prefix(i, store):
    parts = i.split('.'); assert parts[0] == store, i
    return '.'.join(parts[1:-1])

# (store, relprefix) -> (domain, phase, feature, row)
M = {
 # ---- twsemcp platform (①) ----
 ('twsemcp','toolkit.factory'):('platform',1,'tool-factory','I2'),
 ('twsemcp','toolkit.decorators'):('platform',1,'tool-decorators','I2'),
 ('twsemcp','toolkit.params'):('platform',1,'tool-params','I2'),
 ('twsemcp','toolkit.response-limit'):('platform',1,'response-limit','I2'),
 ('twsemcp','toolkit.structured'):('platform',1,'structured-output','I2'),
 ('twsemcp','toolkit.validation'):('platform',1,'tool-validation','I2'),
 ('twsemcp','tools'):('platform',1,'tool-registry','I2'),
 ('twsemcp','server'):('platform',1,'server-health','I3'),
 ('twsemcp','utils.api-client'):('platform',1,'api-client','I1'),
 ('twsemcp','utils.circuit-breaker'):('platform',1,'circuit-breaker','I1'),
 ('twsemcp','utils.date-helper'):('platform',1,'date-helper','I6'),
 ('twsemcp','utils.deadline'):('platform',1,'deadline','I1'),
 ('twsemcp','utils.formatters'):('platform',1,'formatters','I6'),
 ('twsemcp','utils.http-transport'):('platform',1,'http-transport','I1'),
 ('twsemcp','utils.pagination'):('platform',1,'pagination','I6'),
 # ---- twsemcp marketdata (②) ----
 ('twsemcp','services.market-snapshot'):('marketdata',2,'market-snapshot','A2'),
 ('twsemcp','services.price-series'):('marketdata',2,'price-series','A1'),
 ('twsemcp','sources.columns'):('marketdata',2,'column-normalization','A1'),
 ('twsemcp','sources.caching'):('platform',3,'cache','I4'),
 ('twsemcp','sources.cbc.exchange-rates'):('marketdata',2,'exchange-rates','A5'),
 ('twsemcp','sources.ndc.indicators'):('marketdata',2,'ndc-indicators','A5'),
 ('twsemcp','sources.mops.financial-statements'):('marketdata',2,'mops-financial-statements','A4'),
 ('twsemcp','sources.mops.monthly-revenue'):('marketdata',2,'mops-monthly-revenue','A4'),
 ('twsemcp','sources.mops.t35sc09'):('marketdata',2,'mops-t35sc09','A4'),
 ('twsemcp','sources.mops.legacy'):('marketdata',2,'mops-legacy','A4'),
 ('twsemcp','sources.mops.major-news'):('marketdata',2,'mops-major-news','H1'),
 ('twsemcp','sources.mops.investor-conference'):('marketdata',2,'mops-investor-conference','K'),
 ('twsemcp','sources.twse.stock-day'):('marketdata',2,'stock-daily-source','A1'),
 ('twsemcp','sources.twse.stock-day-avg'):('marketdata',2,'stock-daily-avg-source','A1'),
 ('twsemcp','sources.twse.bwibbu-d'):('marketdata',2,'bwibbu-source','A1'),
 ('twsemcp','sources.twse.mi-5mins-hist'):('marketdata',2,'mi-5mins-source','A1'),
 ('twsemcp','sources.twse.mi-index'):('marketdata',2,'mi-index','A3'),
 ('twsemcp','sources.twse.fmnptk'):('marketdata',2,'fmnptk-source','A4'),
 ('twsemcp','sources.twse.fmsrfk'):('marketdata',2,'fmsrfk-source','A4'),
 ('twsemcp','sources.twse.fmtqik'):('marketdata',2,'fmtqik-source','A4'),
 ('twsemcp','sources.twse.twt49u'):('marketdata',2,'twt49u-source','K'),
 ('twsemcp','sources.tpex.daily-quotes'):('marketdata',2,'tpex-daily-quotes','A1'),
 ('twsemcp','sources.tpex.etf'):('marketdata',2,'tpex-etf','A6'),
 ('twsemcp','sources.tpex.ex-daily-q'):('marketdata',2,'tpex-ex-daily-q','K'),
 ('twsemcp','sources.tpex.pe-qry-date'):('marketdata',2,'tpex-pe-qry-date','A4'),
 ('twsemcp','sources.tpex.trading-stock'):('marketdata',2,'tpex-trading-stock','A1'),
 ('twsemcp','tools.company.basic-info'):('marketdata',2,'company-basic-info','A4'),
 ('twsemcp','tools.company.esg'):('marketdata',2,'company-esg','K'),
 ('twsemcp','tools.company.financials'):('marketdata',2,'company-financials','A4'),
 ('twsemcp','tools.company.listing'):('marketdata',2,'company-listing','K'),
 ('twsemcp','tools.company.news'):('marketdata',2,'company-news','H1'),
 ('twsemcp','tools.etf.daily-nav'):('marketdata',2,'etf-daily-nav','A6'),
 ('twsemcp','tools.etf.holdings'):('marketdata',2,'etf-holdings','A6'),
 ('twsemcp','tools.etf.info'):('marketdata',2,'etf-info','A6'),
 ('twsemcp','tools.etf.monthly-stats'):('marketdata',2,'etf-monthly-stats','A6'),
 ('twsemcp','tools.history.all-stocks-daily-close'):('marketdata',2,'all-stocks-daily-close','A1'),
 ('twsemcp','tools.history.bwibbu-all'):('marketdata',2,'bwibbu-valuation','A1'),
 ('twsemcp','tools.history.exright-day-trading-indices'):('marketdata',2,'exright-day-trading-indices','A3'),
 ('twsemcp','tools.history.market-turnover'):('marketdata',2,'market-turnover','A1'),
 ('twsemcp','tools.history.stock-day'):('marketdata',2,'stock-daily','A1'),
 ('twsemcp','tools.history.stock-day-avg'):('marketdata',2,'stock-daily-avg','A1'),
 ('twsemcp','tools.history.stock-monthly-yearly-history'):('marketdata',2,'stock-monthly-yearly-history','A1'),
 ('twsemcp','tools.history.taiex-index-history'):('marketdata',2,'taiex-index-history','A3'),
 ('twsemcp','tools.macro.exchange-rates'):('marketdata',2,'macro-exchange-rates','A5'),
 ('twsemcp','tools.macro.ndc-indicators'):('marketdata',2,'macro-ndc-indicators','A5'),
 ('twsemcp','tools.market.foreign'):('marketdata',2,'market-foreign','C'),
 ('twsemcp','tools.market.indices'):('marketdata',2,'market-indices','A3'),
 ('twsemcp','tools.market.statistics'):('marketdata',2,'market-statistics','A3'),
 ('twsemcp','tools.mops.dividend'):('marketdata',2,'mops-dividend','K'),
 ('twsemcp','tools.mops.investor-conference'):('marketdata',2,'mops-investor-conference','K'),
 ('twsemcp','tools.mops.major-news'):('marketdata',2,'mops-major-news','H1'),
 ('twsemcp','tools.mops.financial-statements'):('marketdata',2,'mops-financial-statements-tools','A4'),
 ('twsemcp','tools.mops.monthly-revenue'):('marketdata',2,'mops-monthly-revenue-tools','A4'),
 ('twsemcp','tools.mops.treasury-guarantees'):('marketdata',2,'mops-treasury-guarantees','K'),
 ('twsemcp','tools.otc.daily-close'):('marketdata',2,'otc-daily-close','A1'),
 ('twsemcp','tools.otc.exright'):('marketdata',2,'otc-exright','K'),
 ('twsemcp','tools.otc.history'):('marketdata',2,'otc-history','A1'),
 ('twsemcp','tools.otc.index'):('marketdata',2,'otc-index','A3'),
 ('twsemcp','tools.otc.odd-lot'):('marketdata',2,'otc-odd-lot','C'),
 ('twsemcp','tools.otc.trading-halt'):('marketdata',2,'otc-trading-halt','K'),
 ('twsemcp','tools.otc.valuation-holdings'):('marketdata',2,'otc-valuation-holdings','K'),
 ('twsemcp','tools.other'):('marketdata',2,'other-tools','A7'),
 ('twsemcp','tools.realtime.stock-info'):('marketdata',2,'realtime-quote','A2'),
 ('twsemcp','tools.trading.dividend-schedule'):('marketdata',2,'dividend-schedule','K'),
 ('twsemcp','tools.trading.etf'):('marketdata',2,'trading-etf','A6'),
 ('twsemcp','tools.trading.market'):('marketdata',2,'trading-market','K'),
 ('twsemcp','tools.trading.warrants'):('marketdata',2,'warrants','K'),
 ('twsemcp','utils.mops'):('marketdata',2,'mops-client','A4'),
 ('twsemcp','utils.sitca'):('marketdata',2,'sitca-client','A6'),
 # ---- twsemcp derivatives (②, B) ----
 ('twsemcp','tools.taifex.daily-market-report'):('derivatives',2,'daily-market-report','B1'),
 ('twsemcp','tools.taifex.futures-position'):('derivatives',2,'futures-position','B2'),
 ('twsemcp','tools.taifex.institutional-details'):('derivatives',2,'institutional-details','B2'),
 ('twsemcp','tools.taifex.institutional-general'):('derivatives',2,'institutional-general','B2'),
 ('twsemcp','tools.taifex.intraday'):('derivatives',2,'intraday','B5'),
 ('twsemcp','tools.taifex.large-traders-oi'):('derivatives',2,'large-traders-oi','B2'),
 ('twsemcp','tools.taifex.margin'):('derivatives',2,'margin','B4'),
 ('twsemcp','tools.taifex.options-analytics'):('derivatives',2,'options-analytics','B3'),
 ('twsemcp','tools.taifex.put-call-ratio'):('derivatives',2,'put-call-ratio','B3'),
 ('twsemcp','tools.taifex.trading-statistics'):('derivatives',2,'trading-statistics','B6'),
 ('twsemcp','sources.taifex.daily-report'):('derivatives',2,'taifex-daily-report','B1'),
 ('twsemcp','sources.taifex.download'):('derivatives',2,'taifex-download','B6'),
 ('twsemcp','sources.taifex.institutional'):('derivatives',2,'taifex-institutional','B2'),
 ('twsemcp','sources.taifex.large-traders'):('derivatives',2,'taifex-large-traders','B2'),
 ('twsemcp','sources.taifex.put-call-ratio'):('derivatives',2,'taifex-put-call-ratio','B3'),
 ('twsemcp','sources.taifex.ticks'):('derivatives',2,'taifex-ticks','B6'),
 ('twsemcp','utils.taifex'):('derivatives',2,'taifex-client','B6'),
 # ---- twsemcp chips (②, C) ----
 ('twsemcp','sources.institutional'):('chips',2,'institutional-client','C'),
 ('twsemcp','sources.mops.insiders'):('chips',2,'mops-insiders','C'),
 ('twsemcp','sources.tdcc.opendata'):('chips',2,'tdcc-opendata','C'),
 ('twsemcp','sources.tdcc.qry-stock'):('chips',2,'tdcc-qry-stock','C'),
 ('twsemcp','sources.twse.bfi82u'):('chips',2,'bfi82u','C'),
 ('twsemcp','sources.twse.bfiauu'):('chips',2,'bfiauu','C'),
 ('twsemcp','sources.twse.mi-margn'):('chips',2,'mi-margn','C'),
 ('twsemcp','sources.twse.mi-qfiis'):('chips',2,'mi-qfiis','C'),
 ('twsemcp','sources.twse.t86'):('chips',2,'t86','C'),
 ('twsemcp','sources.twse.twt93u'):('chips',2,'twt93u','C'),
 ('twsemcp','sources.twse.twtasu'):('chips',2,'twtasu','C'),
 ('twsemcp','sources.twse.twtb4u'):('chips',2,'twtb4u','C'),
 ('twsemcp','sources.tpex.insti-daily'):('chips',2,'tpex-insti-daily','C'),
 ('twsemcp','sources.tpex.insti-summary'):('chips',2,'tpex-insti-summary','C'),
 ('twsemcp','sources.tpex.margin-balance'):('chips',2,'tpex-margin-balance','C'),
 ('twsemcp','sources.tpex.qfii'):('chips',2,'tpex-qfii','C'),
 ('twsemcp','tools.history.block-trades-detail'):('chips',2,'block-trades-detail','C'),
 ('twsemcp','tools.history.foreign-holdings-history'):('chips',2,'foreign-holdings-history','C'),
 ('twsemcp','tools.history.institutional'):('chips',2,'institutional','C'),
 ('twsemcp','tools.history.institutional-amounts'):('chips',2,'institutional-amounts','C'),
 ('twsemcp','tools.history.margin-balance'):('chips',2,'margin-balance','C'),
 ('twsemcp','tools.history.short-sale-lending'):('chips',2,'short-sale-lending','C'),
 ('twsemcp','tools.mops.insiders'):('chips',2,'mops-insiders-tools','C'),
 ('twsemcp','tools.otc.institutional-summary'):('chips',2,'otc-institutional-summary','C'),
 ('twsemcp','tools.tdcc.shareholding-distribution'):('chips',2,'shareholding-distribution','C'),
 ('twsemcp','utils.institutional'):('chips',2,'institutional-utils','C'),
 # ---- twsemcp technical (②, D) ----
 ('twsemcp','utils.indicators'):('technical',2,'indicators','D'),
 ('twsemcp','tools.analytics.price-tools'):('technical',2,'price-tools','D'),
 # ---- twsemcp screening (③, E) ----
 ('twsemcp','tools.analytics.screening'):('screening',3,'value-screener','E'),
 # ---- twsemcp prompts (③, J) ----
 ('twsemcp','prompts'):('prompts',3,'registry','J'),
 ('twsemcp','prompts.company-fundamental-healthcheck-prompt'):('prompts',3,'fundamental-healthcheck','J'),
 ('twsemcp','prompts.dividend-investment-strategy-prompt'):('prompts',3,'dividend-strategy','J'),
 ('twsemcp','prompts.foreign-investment-analysis-prompt'):('prompts',3,'foreign-investment-analysis','J'),
 ('twsemcp','prompts.institutional-flow-prompt'):('prompts',3,'institutional-flow','J'),
 ('twsemcp','prompts.investment-screening-prompt'):('prompts',3,'investment-screening','J'),
 ('twsemcp','prompts.market-hotspot-monitoring-prompt'):('prompts',3,'hotspot-monitoring','J'),
 ('twsemcp','prompts.pre-trade-risk-scan-prompt'):('prompts',3,'pre-trade-risk-scan','J'),
 ('twsemcp','prompts.taifex-derivatives-prompt'):('prompts',3,'taifex-derivatives','J'),
 ('twsemcp','prompts.twse-stock-trend-prompt'):('prompts',3,'stock-trend-analysis','J'),
 # ---- maverick platform (①/③) ----
 ('maverick','platform.http'):('platform',1,'http-resilience','I1'),
 ('maverick','server.app'):('platform',1,'server-app','I3'),
 ('maverick','server.assembly'):('platform',1,'server-assembly','I3'),
 ('maverick','platform.cache'):('platform',3,'cache','I4'),
 ('maverick','platform.config'):('platform',3,'config','I5'),
 ('maverick','platform.db'):('platform',3,'db','I4'),
 ('maverick','platform.llm'):('platform',3,'llm','I5'),
 ('maverick','platform.serde'):('platform',3,'serde','I5'),
 ('maverick','platform.telemetry'):('platform',3,'telemetry','I5'),
 # ---- maverick technical (②, D) ----
 ('maverick','technical.analysis'):('technical',2,'analysis','D'),
 ('maverick','technical.config'):('technical',2,'config','D'),
 ('maverick','technical.indicators'):('technical',2,'indicators-ext','D'),
 ('maverick','technical.service'):('technical',2,'service','D'),
 ('maverick','technical.tools'):('technical',2,'tool-surface','D'),
 # ---- maverick backtest (③, F) ----
 ('maverick','backtesting'):('backtest',3,'engine-root','F1'),
 ('maverick','backtesting.analysis'):('backtest',3,'analysis','F7'),
 ('maverick','backtesting.engine'):('backtest',3,'engine','F1'),
 ('maverick','backtesting.optimization'):('backtest',3,'optimization','F4'),
 ('maverick','backtesting.service'):('backtest',3,'service','F1'),
 ('maverick','backtesting.service-ml'):('backtest',3,'service-ml','F9'),
 ('maverick','backtesting.service-support'):('backtest',3,'service-support','F5'),
 ('maverick','backtesting.service-walk-forward'):('backtest',3,'walk-forward','F5'),
 ('maverick','backtesting.strategies.base'):('backtest',3,'strategies-base','F3'),
 ('maverick','backtesting.strategies.ml.adaptive'):('backtest',3,'ml-adaptive','F9'),
 ('maverick','backtesting.strategies.ml.ensemble'):('backtest',3,'ml-ensemble','F9'),
 ('maverick','backtesting.strategies.ml.ensemble-voting'):('backtest',3,'ml-ensemble-voting','F9'),
 ('maverick','backtesting.strategies.ml.feature-engineering'):('backtest',3,'ml-feature-engineering','F9'),
 ('maverick','backtesting.strategies.ml.hybrid-adaptive'):('backtest',3,'ml-hybrid-adaptive','F9'),
 ('maverick','backtesting.strategies.ml.ml-predictor'):('backtest',3,'ml-predictor','F9'),
 ('maverick','backtesting.strategies.ml.online-features'):('backtest',3,'ml-online-features','F9'),
 ('maverick','backtesting.strategies.ml.online-learning'):('backtest',3,'ml-online-learning','F9'),
 ('maverick','backtesting.strategies.ml.regime-aware'):('backtest',3,'ml-regime-aware','F9'),
 ('maverick','backtesting.strategies.ml.regime-detector'):('backtest',3,'ml-regime-detector','F9'),
 ('maverick','backtesting.strategies.ml.regime-features'):('backtest',3,'ml-regime-features','F9'),
 ('maverick','backtesting.strategies.parser'):('backtest',3,'strategy-parser','F8'),
 ('maverick','backtesting.strategies.signals'):('backtest',3,'signals','F3'),
 ('maverick','backtesting.strategies.templates'):('backtest',3,'strategy-templates','F3'),
 ('maverick','backtesting.tools'):('backtest',3,'tools','F1'),
 ('maverick','backtesting.tools-ml'):('backtest',3,'tools-ml','F9'),
 ('maverick','backtesting.tools-support'):('backtest',3,'tools-support','F5'),
 # ---- maverick portfolio (③, G) ----
 ('maverick','maverick.portfolio.journal'):('portfolio',3,'journal','G2'),
 ('maverick','maverick.portfolio.ledger'):('portfolio',3,'ledger','G1'),
 ('maverick','maverick.portfolio.risk'):('portfolio',3,'risk','G4'),
 ('maverick','maverick.portfolio.service'):('portfolio',3,'service','G1'),
 ('maverick','maverick.portfolio.service-journal'):('portfolio',3,'service-journal','G2'),
 ('maverick','maverick.portfolio.service-risk'):('portfolio',3,'service-risk','G4'),
 ('maverick','maverick.portfolio.service-watchlist'):('portfolio',3,'service-watchlist','G3'),
 ('maverick','maverick.portfolio.tools'):('portfolio',3,'tools','G6'),
 ('maverick','maverick.portfolio.tools-journal'):('portfolio',3,'tools-journal','G6'),
 ('maverick','maverick.portfolio.watchlist'):('portfolio',3,'watchlist','G3'),
 ('maverick','portfolio.analysis'):('portfolio',3,'analysis','G5'),
 ('maverick','portfolio.config'):('portfolio',3,'config','G1'),
 ('maverick','portfolio.data'):('portfolio',3,'data','G1'),
 # ---- maverick screening (③, E) ----
 ('maverick','screening.data'):('screening',3,'data','E'),
 ('maverick','screening.screens'):('screening',3,'screens','E'),
 ('maverick','screening.service'):('screening',3,'service','E'),
 ('maverick','screening.tools'):('screening',3,'tools','E'),
 # ---- maverick prompts (③, J) ----
 ('maverick','server.prompts'):('prompts',3,'workflow-prompts','J'),
 # ---- maverick research (④, H) ----
 ('maverick','research'):('research',4,'research-root','H'),
 ('maverick','research.agents.analyzer'):('research',4,'analyzer','H'),
 ('maverick','research.agents.graph'):('research',4,'graph','H'),
 ('maverick','research.agents.subagents'):('research',4,'subagents','H'),
 ('maverick','research.agents.synthesis'):('research',4,'synthesis','H3'),
 ('maverick','research.config'):('research',4,'config','H'),
 ('maverick','research.providers.base'):('research',4,'providers-base','H1'),
 ('maverick','research.providers.exa'):('research',4,'provider-exa','H1'),
 ('maverick','research.providers.scoring'):('research',4,'scoring','H2'),
 ('maverick','research.providers.searxng'):('research',4,'provider-searxng','H1'),
 ('maverick','research.service'):('research',4,'service','H'),
 ('maverick','research.service-support'):('research',4,'service-support','H'),
 ('maverick','research.tools'):('research',4,'tools','H'),
 # ---- maverick evals (④, I7) ----
 ('maverick','evals.review.server'):('evals',4,'review-server','I7'),
 ('maverick','evals.tool-surface.agent-server'):('evals',4,'agent-server','I7'),
 ('maverick','evals.tool-surface.agent-trace'):('evals',4,'agent-trace','I7'),
 ('maverick','evals.tool-surface.jev'):('evals',4,'jev','I7'),
 ('maverick','evals.tool-surface.judge'):('evals',4,'judge','I7'),
 ('maverick','evals.tool-surface.seed'):('evals',4,'seed','I7'),
}

# node-level exclusions (store, last-segment) — A8/I8 dev tools
EXCL_NODES = {('twsemcp','discover-tool-modules'),('twsemcp','show-only-sources')}
# prefix-level exclusions (A8 US/global, I8 dev)
EXCL_PREFIX = lambda store, p: (store=='maverick' and (p.startswith('market-data') or p.startswith('scripts') or p=='tools.check-docs-catalog'))

# NEW design/contract nodes (grounding b): (id, type, phase, feature, row, contract)
NEW_NODES = [
 ('bawan.platform.symbol-namespace','design-decision',1,'symbol-namespace','決策#5',None),
 ('bawan.platform.module-architecture','design-decision',1,'module-architecture','design§5.2',None),
 ('bawan.backtest.data-adapter','design-decision',3,'data-adapter','F-fetch-frame',None),
 ('bawan.screening.value-api','design-decision',4,'value-api','E',None),
 ('bawan.screening.momentum-api','design-decision',4,'momentum-api','E',None),
 ('bawan.evals.interface','design-decision',4,'interface','I7',None),
 ('bawan.research.sentiment-index','requirement',4,'sentiment-index','H2','bawan/docs/contracts/sentiment-index.md'),
 ('bawan.research.synthesis-report','requirement',4,'synthesis-report','H3','bawan/docs/contracts/synthesis-report.md'),
 ('bawan.evals.harness','requirement',4,'harness','I7','bawan/docs/contracts/evals-harness.md'),
]

# ---- map nodes ----
groups = collections.OrderedDict()  # bawan_id -> dict
unmapped = []
excluded = []
for store in ('twsemcp','maverick'):
    for n in D[store]:
        i = n['id']; last = i.split('.')[-1]; p = rel_prefix(i, store)
        if (store, last) in EXCL_NODES or EXCL_PREFIX(store, p):
            excluded.append(i); continue
        key = (store, p)
        if key not in M:
            unmapped.append(i); continue
        domain, phase, feature, row = M[key]
        bid = f'bawan.{domain}.{feature}'
        g = groups.setdefault(bid, {'domain':domain,'phase':phase,'feature':feature,'row':row,'nodes':[],'srcs':[]})
        g['nodes'].append((store, i, n['title'], n.get('ears'), n.get('nature'), n.get('type')))
        for s in parse_srcs(n['fmraw']):
            g['srcs'].append((store, s))

if unmapped:
    print("!! UNMAPPED (add to mapping):"); [print("  ",u) for u in unmapped]; sys.exit(1)

# ---- report ----
print(f"excluded: {len(excluded)} nodes")
print(f"mapped old nodes: {sum(len(g['nodes']) for g in groups.values())} -> {len(groups)} bawan feature-nodes")
print(f"NEW design/contract nodes: {len(NEW_NODES)}")
print(f"TOTAL planned bawan nodes: {len(groups)+len(NEW_NODES)}")
byphase = collections.Counter()
for g in groups.values(): byphase[g['phase']] += 1
for _,_,ph,_,_,_ in NEW_NODES: byphase[ph] += 1
print("by phase:", dict(sorted(byphase.items())))
bydom = collections.Counter()
for g in groups.values(): bydom[g['domain']] += 1
for bid,t,ph,f,row,c in NEW_NODES: bydom[bid.split('.')[1]] += 1
print("by domain:", dict(sorted(bydom.items())))

# dump machine-readable for the markdown writer
out = {'groups':{k:{kk:(vv if kk!='nodes' else [[s,i,ti,e,na,ty] for (s,i,ti,e,na,ty) in vv]) for kk,vv in g.items()} for k,g in groups.items()},
       'new':NEW_NODES}
json.dump(out, open('/mnt/md0/raid0_home/sensei/works/stock/bawan/scripts/inventory-data.json','w'), ensure_ascii=False, indent=1)
print("wrote inventory-data.json")