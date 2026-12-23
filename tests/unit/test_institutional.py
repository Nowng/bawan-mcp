"""Unit tests for the shared institutional-flow adapter (bawan/sources/institutional.py).

The dataclasses (Trades / InstitutionalFlow / FlowDay / InstitutionalAmount) are exercised through
the tpex client tests; this file covers the ``shares()`` parser used to read 股數 (share-count)
columns, which raises on non-numeric upstream cells.
"""
import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.institutional import InstitutionalFlow, Trades, shares


@pytest.mark.parametrize(
    "text,expected",
    [("1,050,000", 1050000), ("0", 0), ("12,345", 12345), ("1,234,567", 1234567)],
)
def test_shares_parses_thousands_separated_counts(text, expected):
    assert shares(text, "來源", "欄位") == expected


@pytest.mark.parametrize("text", ["--", "", "-", "N/A"])
def test_shares_rejects_non_counts(text):
    with pytest.raises(UpstreamFormatError, match="不是股數"):
        shares(text, "來源", "欄位")


# --- InstitutionalFlow adapts both markets' layouts ---------------------------------------

def _tpex_shape():
    """A TPEx insti/dailyTrade record: all seven groups published, splits included."""
    return InstitutionalFlow(
        code="2330", name="台積電",
        foreign=Trades(buy=1050000, sell=830000, net=220000),
        foreign_ex_dealer=Trades(buy=1000000, sell=800000, net=200000),
        foreign_dealer=Trades(buy=50000, sell=30000, net=20000),
        trust=Trades(buy=300000, sell=250000, net=50000),
        dealer=Trades(buy=140000, sell=125000, net=15000),
        dealer_self=Trades(buy=100000, sell=90000, net=10000),
        dealer_hedge=Trades(buy=40000, sell=35000, net=5000),
        total_net=285000,
    )


def _t86_shape():
    """A TWSE T86 record from the oldest layout: the 自營商 total publishes net only, no splits."""
    return InstitutionalFlow(
        code="2317", name="鴻海",
        foreign=Trades(buy=80000, sell=75000, net=5000),
        foreign_ex_dealer=None,
        foreign_dealer=None,
        trust=Trades(buy=20000, sell=18000, net=2000),
        dealer=Trades(buy=None, sell=None, net=3000),
        dealer_self=None,
        dealer_hedge=None,
        total_net=10000,
    )


def test_tpex_shape_resolves_each_investor_group():
    f = _tpex_shape()
    assert f.net("foreign") == 220000
    assert f.net("trust") == 50000
    assert f.net("dealer") == 15000
    assert f.net("total") == 285000
    assert f.net("foreign_dealer") == 285000  # unnamed groups fall back to the total


def test_t86_shape_resolves_from_net_only_dealer_total():
    f = _t86_shape()
    assert f.net("foreign") == 5000
    assert f.net("trust") == 2000
    assert f.net("dealer") == 3000  # 自營商 total with buy/sell None still yields its net
    assert f.net("total") == 10000
