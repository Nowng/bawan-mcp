---
id: bawan.taalgo.portfolio-optimizer-reverse
type: requirement
ears: state
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: TA/algo — Phase 2b：portfolio_optimize PyPortfolioOpt 優化器逆向
sources:
  - path: bawan/2026-12-18-bawan-phase2-plan.md
    startLine: 65
    endLine: 89
    digest: sha256:ff448e2f2988a86b13847ec76d8749c49028847f6e3800ab19e559d9fc6e936a
    certainty: static
  - path: bawan-mcp/.venv/lib/python3.13/site-packages/pypfopt/efficient_frontier/efficient_frontier.py
    startLine: 15
    endLine: 460
    digest: sha256:9df5050e105357b9ccf7b9353a555af7581e978db9d12651d1cc80a29e23a059
    certainty: static
  - path: bawan-mcp/.venv/lib/python3.13/site-packages/pypfopt/base_optimizer.py
    startLine: 25
    endLine: 124
    digest: sha256:85e21e4e7076484d7899737ca5888573baa632beb67d2fdff67bfe3ac82390aa
    certainty: static
  - path: bawan-mcp/.venv/lib/python3.13/site-packages/pypfopt/expected_returns.py
    startLine: 29
    endLine: 40
    digest: sha256:c5308698a91c811ef0979cfc371214c29d93517724aa4d96189581ad7277fa6d
    certainty: static
  - path: bawan-mcp/.venv/lib/python3.13/site-packages/pypfopt/risk_models.py
    startLine: 150
    endLine: 178
    digest: sha256:3119effac2b4033ac01f407e96fa64bf1031285e7cb361d8f2dc39f700ac31d9
    certainty: static
  - path: bawan-mcp/.venv/lib/python3.13/site-packages/pypfopt/hierarchical_portfolio.py
    startLine: 25
    endLine: 204
    digest: sha256:c04293ceafe7b5a5b8c7a60c5d20cf2ec15471408f9961fe9c0f9f5dc9e4a3ec
    certainty: static
edges: []
review:
  - at: 2026-12-18
    by: agent
    action: create
    note: §2B 前置 gate：PyPortfolioOpt 4
      優化器（max_sharpe/min_volatility/efficient_risk/HRP）＋輸入管線＋solver 契約逆向；送用戶
      confirm gate。
  - at: 2026-12-18
    by: user
    action: transition
    note: 使用者裁示確認（m17887）。
---

