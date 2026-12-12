import time
import pytest
from bawan.platform.deadline import time_budget, request_timeout, budget_exceeded
from bawan.platform.errors import DeadlineExceeded


def test_request_timeout_returns_full_when_budget_large():
    with time_budget(30):
        left, shortened = request_timeout(5)
        assert left > 0 and shortened is False


def test_request_timeout_shortened_when_budget_smaller():
    with time_budget(2):
        left, shortened = request_timeout(30)
        assert shortened is True and left <= 2


def test_request_timeout_raises_when_budget_spent():
    with time_budget(0.0):
        time.sleep(0.01)
        with pytest.raises(DeadlineExceeded):
            request_timeout(5)


def test_nested_budget_never_extends():
    with time_budget(10):
        with time_budget(60):  # outer (10) still governs
            left, _ = request_timeout(5)
            assert left <= 10