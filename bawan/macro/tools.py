"""15 fastmcp tools over the locally-synced TW macro/financial statistics cache.

Ported from the stock twei repo (``twei/twei/server.py`` @ 031701e, MIT © 2026 Nowng)
to bawan's fastmcp + ToolRegistrar conventions. The logic layer is untouched: every
tool delegates to :mod:`bawan.macro.queries` / :mod:`bawan.macro.sync` /
:mod:`bawan.macro.analytics`; signatures mirror twei verbatim, docstrings are
expanded to bawan's 回傳/Args style for small-model consumers.

Naming per stock/bawan/2026-12-17-bawan-twei-merge-plan.md §1 (user ruling: ``bawan_``
prefix everywhere, ``twei_`` middle token on generic/easily-confused names);
specs ``bawan.macro.twei-merge.{query,analytics}-tools-batch``.

Division of labour vs ``bawan.market_data.macro``: that sub-domain wraps LIVE HTTP
APIs (NDC signal table, exchange rates); this domain reads the LOCAL SQLite cache —
7 official feeds with long/rolling history, refreshed via ``bawan_twei_sync``.
"""

from __future__ import annotations

from pathlib import Path

from fastmcp import FastMCP

from ..platform.api_client import TWSEAPIClient
from ..platform.decorators import handle_api_errors
from . import analytics, db, queries
from . import sync as sync_mod


def register_tools(mcp: FastMCP, client: TWSEAPIClient | None = None) -> None:
    """Register the 15 macro-cache tools.

    ``client`` is accepted for the domain-registration signature but unused: every
    tool reads the local SQLite cache, never a live API. The DB path is resolved at
    registration (server-build) time via :func:`bawan.macro.sync.default_db_path`
    (env ``BAWAN_MACRO_DB``, else ``<bawan-mcp root>/macro.db``).
    """
    db_path: Path = sync_mod.default_db_path()

    # ------------------------------------------------- query tools (7)

    @mcp.tool
    @handle_api_errors()
    def bawan_twei_sync(sources: list[str] | None = None) -> list[dict]:
        """同步總經資料來源到本地 SQLite 快取（預設全部 7 個來源：cbc、securities、ndc、mol、bot、customs、stocks）。
        per-source 隔離：單一來源失敗不影響其他來源；滾動視窗來源（mol、bot、stocks）靠重複同步累積歷史。

        回傳：每個來源的同步結果列（含錯誤訊息，若有）

        Args:
            sources: 要同步的來源代號列表；預設 None＝全部 7 個
        """
        conn = db.connect(db_path)
        try:
            return sync_mod.sync_all(conn, sources)
        finally:
            conn.close()

    @mcp.tool
    @handle_api_errors()
    def bawan_twei_sync_status() -> list[dict]:
        """查詢各來源最近一次同步狀態、列數統計與最後成功時間。同步前建議先看這裡判斷資料新鮮度。

        回傳：各來源狀態列（來源、最後成功時間、列數等）
        """
        conn = db.connect(db_path)
        try:
            return queries.sync_status(conn)
        finally:
            conn.close()

    @mcp.tool
    @handle_api_errors()
    def bawan_search_indicators(query: str, limit: int = 20) -> list[dict]:
        """依關鍵字搜尋指標目錄（FTS5 全文搜尋＋CJK LIKE 備援）。找指標的第一站：先用本工具找 code，再用 bawan_twei_get_series 取數。

        回傳：指標列（id、source、code、name、unit、frequency、觀測日期範圍）

        Args:
            query: 關鍵字（如「出口」「本益比」「燈號」）
            limit: 回傳筆數上限（預設 20）
        """
        conn = db.connect(db_path)
        try:
            return queries.search_indicators(conn, query, limit)
        finally:
            conn.close()

    @mcp.tool
    @handle_api_errors()
    def bawan_describe_indicator(source: str, code: str) -> dict | None:
        """單一指標完整後設資料：單位、頻率、維度、觀測值起訖與筆數。取數前確認單位與頻率。

        回傳：指標後設資料 dict（含 obs_count／obs_non_null）；找不到時回傳 None

        Args:
            source: 來源代號（如 cbc、ndc、customs）
            code: 指標代碼（如 EG43M01）
        """
        conn = db.connect(db_path)
        try:
            ind = queries.get_indicator(conn, source, code)
            if ind is None:
                return None
            n = conn.execute(
                "SELECT COUNT(*) AS n, COUNT(value) AS nv FROM obs WHERE indicator_id = ?",
                (ind["id"],),
            ).fetchone()
            ind["obs_count"] = n["n"]
            ind["obs_non_null"] = n["nv"]
            return ind
        finally:
            conn.close()

    @mcp.tool
    @handle_api_errors()
    def bawan_twei_get_series(
        source: str,
        code: str,
        start: str | None = None,
        end: str | None = None,
        dims: dict | None = None,
        limit: int = 1000,
    ) -> list[dict]:
        """取單一指標的時間序列觀測值（本地快取）。日期格式 YYYY-MM-DD。

        回傳：觀測列（date、value 等）；指標不存在時回傳空列表

        Args:
            source: 來源代號（如 cbc、ndc、customs、stocks）
            code: 指標代碼
            start: 起始日期（含），預設 None＝不限
            end: 截止日期（含），預設 None＝不限
            dims: 維度名→值（如 {"Table1": "業務證"}）；多維度來源需指定
            limit: 回傳筆數上限（預設 1000）
        """
        conn = db.connect(db_path)
        try:
            ind = queries.get_indicator(conn, source, code)
            if ind is None:
                return []
            dim_tuple = tuple((dims or {}).get(d) for d in ("Table1", "Table2", "Table3", "Table4"))
            if dims and not any(v is not None for v in dim_tuple):
                return []
            return queries.get_observations(
                conn, ind["id"], start=start, end=end, limit=limit, dims=dim_tuple
            )
        finally:
            conn.close()

    @mcp.tool
    @handle_api_errors()
    def bawan_twei_compare(series: list[dict], start: str | None = None, end: str | None = None) -> list[dict]:
        """多序列日期對齊比較（本地快取）。適合兩條以上序列的走勢對照（如出口年增 vs 股價指數）。

        回傳：[{date, "<source>:<code>": value, ...}]，最後一列 "_columns" 標註各欄位來源；無資料回傳空列表

        Args:
            series: 序列規格串列，每項 {"source": ..., "code": ..., "dims": {...}}（dims 可省略）
            start: 起始日期（含），預設 None＝不限
            end: 截止日期（含），預設 None＝不限
        """
        import pandas as pd

        conn = db.connect(db_path)
        try:
            frames: dict[str, pd.Series] = {}
            for spec in series:
                ind = queries.get_indicator(conn, spec["source"], spec["code"])
                if ind is None:
                    continue
                dims = spec.get("dims") or {}
                dim_tuple = tuple(dims.get(d) for d in ("Table1", "Table2", "Table3", "Table4"))
                rows = queries.get_observations(
                    conn, ind["id"], start=start, end=end, limit=100_000,
                    dims=dim_tuple if any(v is not None for v in dim_tuple) else None,
                )
                key = f"{spec['source']}:{spec['code']}"
                if dims:
                    key += ":" + ",".join(f"{k}={v}" for k, v in sorted(dims.items()))
                frames[key] = pd.Series(
                    {r["date"]: r["value"] for r in rows}, dtype=float
                )
            if not frames:
                return []
            df = pd.DataFrame(frames).sort_index()
            out = [{"date": idx, **{c: (None if pd.isna(v) else v) for c, v in row.items()}}
                   for idx, row in df.iterrows()]
            out.append({"_columns": list(frames)})
            return out
        finally:
            conn.close()

    @mcp.tool
    @handle_api_errors()
    def bawan_twei_latest(source: str | None = None, limit: int = 50) -> list[dict]:
        """各指標最新一期觀測值速查（本地快取），可限縮單一來源。

        回傳：各指標最新觀測列（date、value 等）

        Args:
            source: 限定來源代號；預設 None＝全部來源
            limit: 回傳筆數上限（預設 50）
        """
        conn = db.connect(db_path)
        try:
            return queries.latest_values(conn, source=source, limit=limit)
        finally:
            conn.close()

    # ------------------------------------------------- analysis tools (8)

    @mcp.tool
    @handle_api_errors()
    def bawan_twei_business_cycle() -> dict:
        """景氣循環儀表板（7 源本地快取）：NDC 燈號＋分數＋領先/同時/落後指標，附 CBC 利率、
        GNP、物價、就業等跨來源脈絡，附相位判讀（expansion／peak_risk／recovery／contraction）
        與 signals 旗標。

        分工：只要 NDC 燈號原始欄位用 get_business_cycle_indicators（單一來源、當月查詢）；
        本工具是跨來源儀表板（含歷史脈絡與相位判讀）。回傳為結構化證據與規則式旗標，非投資建議。

        回傳：儀表板 dict（燈號、分數、各指標群、相位、signals）
        """
        conn = db.connect(db_path)
        try:
            return analytics.business_cycle(conn)
        finally:
            conn.close()

    @mcp.tool
    @handle_api_errors()
    def bawan_export_momentum() -> dict:
        """出口/進口/出入超動能（關稅署）：年增率、3 個月滾動年增、歷史新高與趨勢旗標。

        回傳：動能結構化證據 dict 與 signals 旗標（非投資建議）
        """
        conn = db.connect(db_path)
        try:
            return analytics.export_momentum(conn)
        finally:
            conn.close()

    @mcp.tool
    @handle_api_errors()
    def bawan_term_structure() -> dict:
        """利率期限結構（央行）：政策利率/拆款/商票/放款/10Y 公債曲線，附長短利差與
        倒挂/極度壓縮旗標（衰退前兆參考）。

        回傳：曲線結構化證據 dict 與 signals 旗標（非投資建議）
        """
        conn = db.connect(db_path)
        try:
            return analytics.term_structure(conn)
        finally:
            conn.close()

    @mcp.tool
    @handle_api_errors()
    def bawan_credit_conditions() -> dict:
        """信用環境儀表板（央行＋金管會劃撥）：放款/消費貸/建築貸/M1B/M2 年增率＋劃撥存款貢獻率，
        附 credit_expanding／credit_overheating 旗標。

        回傳：信用環境結構化證據 dict 與 signals 旗標（非投資建議）
        """
        conn = db.connect(db_path)
        try:
            return analytics.credit_conditions(conn)
        finally:
            conn.close()

    @mcp.tool
    @handle_api_errors()
    def bawan_twei_market_valuation() -> dict:
        """市場估值（金管會期局上市/上櫃月度快照）：PE、PB（市值÷淨值）、E-P、ERP（E-P−十年公債）、
        市值占 GDP，附各自歷史百分位與昂貴/便宜旗標。

        分工：個股估值用 get_stock_valuation_ratios／get_otc_valuation（單一個股/市場即時）；
        本工具是市場層級月度估值水位（ERP、市值/GDP 百分位）。回傳為結構化證據與規則式旗標，非投資建議。

        回傳：listed／otc 各自的估值指標 dict（含 pct_rank）與 signals
        """
        conn = db.connect(db_path)
        try:
            return analytics.market_valuation(conn)
        finally:
            conn.close()

    @mcp.tool
    @handle_api_errors()
    def bawan_twei_market_sentiment() -> dict:
        """市場情緒（大盤層級）：融資水位（年增/3 月方向）、成交值（3 月變化）、劃撥 3 月淨流、
        股價指數（mom），附量價背離/資金流入流出旗標。

        分工：個股情緒用 research_analyze_sentiment（AI 研究報告）；本工具是大盤籌碼/量價情緒。
        回傳為結構化證據與規則式旗標，非投資建議。

        回傳：情緒儀表板 dict 與 signals
        """
        conn = db.connect(db_path)
        try:
            return analytics.market_sentiment(conn)
        finally:
            conn.close()

    @mcp.tool
    @handle_api_errors()
    def bawan_global_environment() -> dict:
        """國際環境：美/歐 GDP·CPI·出口年增、臺美利差（Fed midpoint−重貼現率）、USD/TWD（mom/yoy），
        附利差走寬/全球需求轉弱旗標。

        回傳：國際環境結構化證據 dict 與 signals 旗標（非投資建議）
        """
        conn = db.connect(db_path)
        try:
            return analytics.global_environment(conn)
        finally:
            conn.close()

    @mcp.tool
    @handle_api_errors()
    def bawan_twei_derive(
        legs: list[dict],
        op: str,
        window: int | None = None,
        weights: dict | None = None,
        threshold: float | None = None,
    ) -> dict:
        """自訂派生計算（本地快取序列）。用於既有分析工具覆蓋不到的計算（如兩序列比值、滾動 z-score、
        自訂加權複合指標）。

        回傳：派生序列結果 dict（含使用的 legs 與參數後設資料）

        Args:
            legs: 序列來源串列：{"source","code","dims"?} 或 {"tool":<既有分析工具>,"series_key":<序列名>}
            op: 運算類型，yoy／mom／pct_rank／zscore／spread／ratio／composite
            window: 滾動視窗筆數（yoy／mom／zscore／pct_rank 等適用）
            weights: composite 專用：{leg_label: weight}
            threshold: composite 專用：偵測穿越的門檻值
        """
        conn = db.connect(db_path)
        try:
            return analytics.derive(conn, legs, op, window=window, weights=weights, threshold=threshold)
        finally:
            conn.close()