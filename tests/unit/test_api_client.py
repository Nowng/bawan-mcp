"""Unit tests for the TWSE API client (offline: canned localhost server)."""

import json

from bawan.platform.api_client import TWSEAPIClient
from tests.helpers import scripted_server


def test_fetch_company_data_returns_matching_row():
    body = json.dumps([{"公司代號": "2330", "公司名稱": "台積電"},
                       {"公司代號": "2317", "公司名稱": "鴻海"}]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        row = client.fetch_company_data("/companies", "2330")
        assert row["公司名稱"] == "台積電"


def test_fetch_company_data_returns_none_when_no_match():
    body = json.dumps([{"公司代號": "2317"}]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        assert client.fetch_company_data("/companies", "9999") is None


def test_fetch_latest_market_data_returns_tail():
    body = json.dumps(list(range(10))).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        client = TWSEAPIClient(base_url=base, user_agent="test")
        assert client.fetch_latest_market_data("/x", count=3) == [7, 8, 9]
