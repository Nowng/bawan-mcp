"""bawan.briefing — §3d 盤後日報编排域。

`post_market_briefing` 一次組裝六節盤後快報：market_overview（指數收盘）、
institutional（三大法人買賣超＋前三強）、credit（券资转化）、block_trades（大宗交易）、
news（MOPS 重大讯息头条）、movers（注意股／处置股要点）。编排层直接呼叫
`bawan/sources/*`（裁示 2：不包现有同步 text 工具，轻量汇总在模块内新写）；
每节独立抓取、独立失败隔离（单节 error 不拖垮整体，顶层恒 success）；平行抓取
（asyncio gather）＋单节超时上限（best-effort：超时放弃等待、线程跑完，裁示 5）。

交易日解析：默认日＝最近交易日（trading-calendar seam，只查一次、未发布不回退，
裁示 7）；显式日期直接传给 sources。
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from bawan.platform.api_client import TWSEAPIClient
    from bawan.platform.registry import ToolRegistrar

logger = logging.getLogger(__name__)

__all__ = ["register_tools"]


def register_tools(registrar: ToolRegistrar, client: TWSEAPIClient | None = None) -> None:
    """Registry discovery entry point（bawan 慣例）。"""
    from bawan.briefing import tools
    from bawan.briefing.service import BriefingService

    tools.configure(BriefingService(client))
    tools.register(registrar)
