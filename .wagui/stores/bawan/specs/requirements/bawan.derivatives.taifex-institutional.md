---
id: bawan.derivatives.taifex-institutional
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: TAIFEX Institutional
sources:
  - path: bawan-mcp/bawan/sources/taifex/institutional.py
    startLine: 171
    endLine: 174
    digest: sha256:74c81516eb4f63ddb3f5caba1bae8097abed7c2adc1d2fe7ccde06a22f0c9633
    certainty: static
  - path: bawan-mcp/bawan/sources/taifex/institutional.py
    startLine: 142
    endLine: 156
    digest: sha256:c444959887cd2731aebf397ba38b46a1255c8eb0472ac626e214f92235e7491e
    certainty: static
  - path: bawan-mcp/bawan/sources/taifex/institutional.py
    startLine: 159
    endLine: 162
    digest: sha256:d3acc8d27af4479ba505b464914382343e1edaaaf4a80d12585a28ff38ef3790
    certainty: static
  - path: bawan-mcp/bawan/sources/taifex/institutional.py
    startLine: 126
    endLine: 139
    digest: sha256:2a4cf9662d1e871466de216b64f56e5ebee4b2cb035dc9393a0a9bafe1004668
    certainty: static
  - path: bawan-mcp/bawan/sources/taifex/institutional.py
    startLine: 111
    endLine: 123
    digest: sha256:cfdeb235005bf16b790c646f2b13dccc5a0b8242e312308edbdab660f46d26ef
    certainty: static
  - path: bawan-mcp/bawan/sources/taifex/institutional.py
    startLine: 165
    endLine: 168
    digest: sha256:5ba10d298d0f770428e83a33c6393a4e11c0a857e01567f2c4a05e2c25277616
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

WHEN a caller requests option 三大法人 positions split by call and put for a contract code (or every contract), THE BAWAN SERVER SHALL fetch callsAndPutsDateDown for the date range and RETURN the ContractPositions with CALL and PUT rows apart, or None when TAIFEX has none; WHEN a by-contract TAIFEX positions page is requested for a date range and an optional contract code (server-side filter), THE BAWAN SERVER SHALL POST the page with the commodityId and RETURN one ContractPositions per row — contract, identity, the twelve long-short figures in 千元, and the 買賣權別 when the page splits call/put — or None when TAIFEX has none; WHEN a caller requests futures 三大法人 positions for a contract code (e.g. TXF, MXF) or every contract, THE BAWAN SERVER SHALL fetch futContractsDateDown for the date range and RETURN the ContractPositions, or None when TAIFEX has none; WHEN a caller requests the 三大法人 positions split by market for a date range, THE BAWAN SERVER SHALL POST futAndOptDateDown and RETURN one SplitPositions per day and identity with futures and options side by side in 千元, or None when TAIFEX has none; WHEN a caller requests the 三大法人 positions for a date range, THE BAWAN SERVER SHALL POST totalTableDateDown and RETURN one IdentityPositions per day and identity (自營商 / 投信 / 外資及陸資) with futures-and-options-together amounts in 百萬元, or None when TAIFEX has none; WHEN a caller requests option 三大法人 positions for a contract code (e.g. TXO) or every contract, THE BAWAN SERVER SHALL fetch optContractsDateDown for the date range and RETURN the ContractPositions, or None when TAIFEX has none.

Derives from twsemcp.sources.taifex.institutional.calls-puts-positions, twsemcp.sources.taifex.institutional.contract-positions, twsemcp.sources.taifex.institutional.futures-contract-positions, twsemcp.sources.taifex.institutional.institutional-split, twsemcp.sources.taifex.institutional.institutional-totals, twsemcp.sources.taifex.institutional.option-contract-positions