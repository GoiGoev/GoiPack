from collections.abc import Iterable
from app.domain.limits import LimitCheckContext
from app.domain.rules import LimitRule
from app.support.errors import DomainError
from app.support.types import CheckResult


class LimitsService:
    def __init__(self, rules: Iterable[LimitRule]):
        self._rules = tuple(rules)

    def check(self, context: LimitCheckContext) -> CheckResult:
        if not isinstance(context, LimitCheckContext):
            raise DomainError("INVALID_CONTEXT")
        for rule in self._rules:
            result = rule.check(context)
            if not isinstance(result, CheckResult):
                raise DomainError("INVALID_RESULT")
            if not result.allowed:
                return result
        return CheckResult(True)


def check_values(service, amount, spent_today, spent_month, contactless=False):
    context = LimitCheckContext(amount, spent_today, spent_month, contactless)
    return service.check(context)


def projected_values(amount, spent_today, spent_month, contactless=False):
    return LimitCheckContext(amount, spent_today, spent_month, contactless).projected_today()
