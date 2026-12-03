import pytest
from datetime import date, datetime, timezone
from decimal import Decimal
from app import api
from app.support.errors import DomainError


def code(expected, operation):
    with pytest.raises(DomainError) as caught:
        operation()
    assert caught.value.code == expected

from app.domain.limits import LimitCheckContext
from app.support.types import money

def test_progression_limit_denial_is_not_cached():
    service = api.create()
    good = LimitCheckContext(money("20"), money("950"), money("950"))
    bad = LimitCheckContext(money("70"), money("950"), money("950"))
    assert service.check(good).allowed
    assert service.check(bad).code == "DAILY_LIMIT_EXCEEDED"
    assert service.check(good).allowed
    assert good.spent_today == bad.spent_today == money("950")

from app.domain.rules import LimitRule
from app.services.limits_service import LimitsService
from app.support.types import CheckResult

def test_progression_limit_control_called_once_per_request():
    calls = []
    class Once(LimitRule):
        def check(self, context):
            calls.append(context)
            if len(calls) == 1: raise DomainError("TEMPORARY")
            return CheckResult(True)
    rules = [Once(money("100"))]
    service = LimitsService(rules)
    rules.clear()
    context = LimitCheckContext(money("10"), money("0"), money("0"))
    code("TEMPORARY", lambda: service.check(context))
    assert len(calls) == 1
    assert service.check(context).allowed and len(calls) == 2

from app.domain.rules import MonthlyLimit, ContactlessLimit
from app.services.limits_service import LimitsService

def test_progression_monthly_limit_boundary_and_order():
    monthly = MonthlyLimit(money("100"))
    good = LimitCheckContext(money("10"), money("0"), money("90"))
    assert monthly.check(good).allowed
    bad = LimitCheckContext(money("10.01"), money("0"), money("90"))
    assert monthly.check(bad).code == "MONTHLY_LIMIT_EXCEEDED"
    assert MonthlyLimit(money("0")).check(good).code == "MONTHLY_LIMIT_EXCEEDED"
    code("CURRENCY_MISMATCH", lambda: MonthlyLimit(money("100", "USD")).check(good))
    both = LimitCheckContext(money("60"), money("0"), money("90"), True)
    assert LimitsService([ContactlessLimit(money("50")), monthly]).check(both).code == "CONTACTLESS_LIMIT_EXCEEDED"
    assert LimitsService([monthly, ContactlessLimit(money("50"))]).check(both).code == "MONTHLY_LIMIT_EXCEEDED"
    assert good.spent_month == money("90")

from app.domain.rules import AmountRangeLimit
from app.domain.limits import LimitCheckContext
from app.support.types import money

def test_progression_extra_lab06():
    rule = AmountRangeLimit(money("10"), money("20"))
    assert rule.check(LimitCheckContext(money("20"), money("0"), money("0"))).allowed
    assert rule.check(LimitCheckContext(money("9"), money("0"), money("0"))).code == "AMOUNT_OUTSIDE_RANGE"
    code("INVALID_CONFIG", lambda: AmountRangeLimit(money("21"), money("20")))
