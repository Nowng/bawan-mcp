# P2 規格討論筆記（2026-12-24）

来源：docs/review/2026-12-24-integrated-review.md §4 P2 五项（#6–#10）＋
docs/review/2026-12-24-bawan-gap-analysis.md。讨论方式：逐项调查→提案→使用者裁示。
调查支撑：外部源查证（TWSE OpenAPI swagger 实查＋web 调查）＋内部 infra researcher delegate。

## 已裁示决定

### P2-6 分点/分支筹码 — 裁示 (a)：Close as known boundary（零工量）
- 分点进出（个股×分点×每日）无免费官方源：TWSE 官方买卖日报表＝eshop 付费 NT$80,000/月且不得散布；
  bsr.twse.com.tw 每档验证码＋爬取违反条款；FinMind 无来源；付费第三方＝blave.org/CMoney datahub/twmarketdata。
- 分点主档已在 repo：`bawan/market_data/market/broker.py:56` get_broker_branch_info（OpenData_BRK02）。
- 法人面已覆盖（T86 三大法人＋chips domain）。
- 行动：不建成交资料管线；在 FEATURE-MAP/边界文件记录为已知边界（P3 待遇）。
  若未来方向改变（愿意付费买源）再重开——届时主档映射层已现成。

### P2-7 价格警示 — 裁示：推荐套餐全案通过（2026-12-24 讨论）
- v1 范围：只做 `price_alert_check`；阈值三类＝价格上穿/下穿、日涨跌幅 ±%、成交量突增（倍数）。
- `event_watch_check` 延后（事件侦测是净新系统＋事件定义属产品决策，不混入 v1）。
- 触发语义：一次性 one-shot——命中→写 alert 历史（复用 pf_risk_alerts 每日去重＋留痕模式，
  portfolio/data.py:125-150）→同日不重复；次日再命中算新触发。不做持续型。
- 评估通道两条并存：(1) 按需＝price_alert_check 工具扫描一次回传当前触发列表；
  (2) 排程＝sync 适配的 scheduler job 定期扫描＋落库（注意 scheduler 限制：register_task 仅 sync、
  in-memory registry 重启丢失、APScheduler 5-field cron）。
- 扫描引擎参考 portfolio_watchlist_brief 即时报价模式（Semaphore 4 并发）。
- 诚实边界：bawan 无法主动推播（MCP pull-based，push 需宿主通道）——写进工具描述＋边界文件。

### P2-8 加值基本面模型 — 裁示：推荐套餐全案通过（2026-12-24 讨论）
- 两个都做，纯计算、零新资料源。
- 本益比河流图（get_pe_river_chart 之类）：BWIBBU_d 日估值（sources/twse/bwibbu_d.py:22）＋价格历史；
  默认回溯 3 年→分位带 5/25/50/75/95 percentile→当前价格落带＋判定（偏低/合理/偏高）；
  回传结构化资料，视觉化由宿主渲染；实作第一步＝实测 BWIBBU_d 历史深度（spike），
  深度不足 fallback＝MOPS EPS 历史＋价格重算。最大未知数，列 spike。
- 财报健检评分（get_company_health_check 之类）：规则式评分，对齐现有 prompt rubric 五维度
  （company_fundamental_healthcheck_prompt.py：获利能力/成长性/财务结构/配息政策/公司治理），
  每维回分明细＋准则行，不做黑箱总分；技术注意：现有 MOPS 工具输出为字串→需建数值解析层
  （或新数值 API），主要工量所在。
- 范围：上市＋上柜（与 get_stock_screener 一致；上柜估值资料较薄，回传标注资料质量）。

### P2-9 自订选股 open criteria — 裁示：推荐套餐全案通过（2026-12-24 讨论）
- 开放程度：策展栏位目录＋JSON 条件，不是 DSL。
- 接口：新工具 screening_run_custom（名可议），JSON 条件 {"all"/"any": [{field, op, threshold}]}，
  all/any 一层巢状；不做表达式语言、不做自定义函数。
- 栏位目录 v1 ≈ 20–30 栏，三来源接线：技术面（scr_results 快照 indicators/flags：SMA/RSI/MACD/
  ATR/成交量，frame_indicators 现成）、估值面（PER/PBR/殖利率：BWIBBU_d＋value_tools）、
  筹码面（外资/投信买卖超 T86、融资融券增减 MI_MARGN/TWT93U）；目录大小＝能便宜接上的栏位数，
  每栏 data wiring 是工量主体。
- 移植契约红线：screens.py 评分规则（maverick 逐字移植 do-not-reformat）、ScreeningCriteria 4 栏、
  ScreenName 封闭 Literal 全部不动；custom 层独立：新栏位目录模组＋新工具＋（如需持久化）独立表，
  不污染 scr_results。
- 两条边界：value_tools 选股维持独立 API（FEATURE-MAP §E 2026-12-12 裁示，custom 层不合并只引用
  栏位）；universe 沿用 universe_max=200 上限机制。

### P2-10 全球行情 — 裁示：維持 A8 不採用（2026-12-24）
- 全球/美股行情超出 bawan 网域（FEATURE-MAP A8）；唯一例外＝get_analyst_consensus（仅 TW tickers）。
- 边界文件记录「产品决策：全球行情超出范围，重启条件＝使用者明确表态」；yfinance 基础可重启。

### 实施优先序 — 裁示：#8 → #7 → #9（2026-12-24）
- #8 先做：S–M 最小、零新 infra；BWIBBU_d 历史深度 spike 先撞，估值数值层喂给 #9 栏位目录。
- #7 中间：M 工量、infra 现成，与 #8 无依赖。
- #9 最后：20–30 栏 wiring 是工量主体，复用 #8 估值数值层＋#7 期间接好的筹码源。

## 讨论状态：已收尾
正式设计文件＝docs/design/2026-12-24-p2-roadmap-design.md；下一步＝使用者审设计→writing-plans。

## 调查关键事实（delegate＋自查汇总）
- 内部 infra：watchlist（portfolio 域 SQLite CRUD，无条件栏位）、pf_risk_alerts 每日去重＋历史留痕模式
  （portfolio/data.py:125-150）、portfolio_watchlist_brief 即时报价扫描（Semaphore 4）、
  scheduler（platform/scheduler.py：APScheduler BackgroundScheduler、register_task 仅 sync、
  in-memory registry 重启丢失、add_job 5-field cron；4 工具；尚无 domain task 注册）。
- #8 原料：BWIBBU_d 日估值源（sources/twse/bwibbu_d.py:22）、screening/value_tools.py
  （get_stock_screener/get_industry_peers）、MOPS 三表＋月营收＋股利工具、get_analyst_consensus；
  财报健检已有 prompt 模板五维度（company_fundamental_healthcheck_prompt.py：获利能力/成长性/
  财务结构/配息政策/公司治理）＝计算版评分可对齐；repo 现无任何历史估值带/复合评分计算。
- #9 现状：ScreeningCriteria 仅 4 栏（min_momentum_score/min_volume/max_price/min_combined_score，
  screening/types.py:44-48）；read_by_criteria 过滤最新持久化快照（scr_results 表，indicators/flags
  自由 JSON 栏）；ScreenName 封闭 Literal；rubric 自 maverick 逐字移植（do-not-reformat 契约）；
  value_tools 与 momentum 两套独立 API（FEATURE-MAP §E 2026-12-12 裁示）。
- 跨域：新域套件须 registry.py SOURCE_TAGS 加条目（否则 LookupError fail-fast）；
  无全域工具计数测试＝逐模块 EXPECTED_TOOLS 契约测试＋文件端追踪（FEATURE-MAP §P）。
- P3 已知边界（gap-analysis）：Tick/分时、价位量分布、公式 DSL（建议 playbook recipe 取代）、
  社群舆情、视觉化由宿主渲染。