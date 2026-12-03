import pytest
from app import api
from app.support.errors import DomainError


def assert_code(code, operation):
    with pytest.raises(DomainError) as error:
        operation()
    assert error.value.code == code

from decimal import Decimal
from app.support.types import Money, money, CheckResult

def test_monthly_limit_boundaries():
    from app.domain.limits import LimitCheckContext
    from app.domain import rules
    assert hasattr(rules, "MonthlyLimit"), "Реализуйте дополнительный MonthlyLimit"
    rule = rules.MonthlyLimit(money("1000"))
    for amount, code in [("100", None), ("100.01", "MONTHLY_LIMIT_EXCEEDED")]:
        item = LimitCheckContext(money(amount), money("0"), money("900"))
        assert rule.check(item) == CheckResult(code is None, code)
    assert_code("CURRENCY_MISMATCH", lambda: rules.MonthlyLimit(money("1", "USD")).check(item))
