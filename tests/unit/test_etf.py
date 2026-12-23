"""Unit tests for the TPEx ETF list/detail source client (bawan/sources/tpex/etf.py).

Faithful port of TWSEMCPServer/sources/tpex/etf.py. TPEx ETF endpoints are POST form-encoded and
return JSON, so the stub client implements ``fetch_bytes`` (returning JSON bytes). Offline: replays
tests/fixtures/tpex/etf_list.json and etf_detail.json — no network.
"""
import json
from pathlib import Path

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.tpex.etf import (
    ETF_LIST_URL,
    TpexEtf,
    tpex_etf_detail,
    tpex_etfs,
)

_FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "tpex"


def _fixture(name: str) -> dict:
    return json.loads((_FIXTURES / name).read_text(encoding="utf-8"))


class _StubClient:
    def __init__(self, resp):
        self._resp = resp
        self.calls = []

    def fetch_bytes(self, url, data=None, method=None, headers=None, timeout=None, cache_ttl=0):
        self.calls.append({"url": url, "data": data, "method": method, "cache_ttl": cache_ttl})
        return json.dumps(self._resp).encode("utf-8")


def test_tpex_etfs_parses_the_fixture():
    etfs = tpex_etfs(_StubClient(_fixture("etf_list.json")), "domestic")
    assert len(etfs) == 2
    first = etfs[0]
    assert isinstance(first, TpexEtf)
    assert first.code == "006201"
    assert first.name == "元大富櫃50"
    assert first.listed == "100/01/27"


def test_tpex_etf_detail_parses_the_fixture():
    sections = tpex_etf_detail(_StubClient(_fixture("etf_detail.json")), "domestic", "006201")
    # the PCF table (only an unnamed link) is skipped → 商品規格 + 標的指數資訊
    assert [s.title for s in sections] == ["商品規格", "標的指數資訊"]
    spec = sections[0]
    assert ("管理費", "0.25%") in spec.items
    # HTML tags stripped, whitespace collapsed
    assert ("基金經理公司網站", "http://www.yuantaetfs.com/") in spec.items
    assert ("指數代號", "CVS50") in sections[1].items


def test_request_shape():
    client = _StubClient(_fixture("etf_list.json"))
    tpex_etfs(client, "domestic")
    call = client.calls[0]
    assert call["url"] == ETF_LIST_URL
    assert call["data"] == {"type": "domestic", "response": "json"}
    assert call["method"] == "POST"
    assert call["cache_ttl"] == 6 * 3600


def test_empty_tables_is_an_empty_list():
    assert tpex_etfs(_StubClient({"tables": []}), "domestic") == []


def test_non_object_reply_is_an_error():
    with pytest.raises(UpstreamFormatError, match="結構已變更"):
        tpex_etfs(_StubClient(["not", "an", "object"]), "domestic")
