from abc import ABC, abstractmethod
from app.domain.limits import LimitCheckContext
from app.support.errors import DomainError
from app.support.types import Money, CheckResult


class LimitRule(ABC):
    def __init__(self, maximum: Money):
        if not isinstance(maximum, Money):
            raise DomainError("INVALID_CONFIG")
        self._maximum = maximum

    @property
    def maximum(self) -> Money:
        return self._maximum

    @abstractmethod
    def check(self, context: LimitCheckContext) -> CheckResult:
        raise NotImplementedError


class TransactionLimit(LimitRule):
    def check(self, context: LimitCheckContext) -> CheckResult:
        context.amount.same_currency(self.maximum)
        if context.amount.amount > self.maximum.amount:
            return CheckResult(False, "TRANSACTION_LIMIT_EXCEEDED")
        return CheckResult(True)


class DailyLimit(LimitRule):
    def check(self, context: LimitCheckContext) -> CheckResult:
        context.amount.same_currency(self.maximum)
        if context.projected_today().amount > self.maximum.amount:
            return CheckResult(False, "DAILY_LIMIT_EXCEEDED")
        return CheckResult(True)


class ContactlessLimit(LimitRule):

    # ИЗМЕНЕНО: реализована проверка бесконтактной оплаты
    def check(self, context: LimitCheckContext) -> CheckResult:

        # Проверяем совпадение валют
        context.amount.same_currency(self.maximum)

        # Если оплата не бесконтактная, ограничение не применяется
        if not context.contactless:
            return CheckResult(True)

        # Проверяем максимальную сумму бесконтактной покупки
        if context.amount.amount > self.maximum.amount:
            return CheckResult(False, "CONTACTLESS_LIMIT_EXCEEDED")

        return CheckResult(True)


class MonthlyLimit(LimitRule):

    # ДОБАВЛЕНО: бонусная проверка месячного лимита
    def check(self, context: LimitCheckContext) -> CheckResult:

        context.amount.same_currency(self.maximum)

        # Рассчитываем месячные расходы после покупки
        if context.projected_month().amount > self.maximum.amount:
            return CheckResult(False, "MONTHLY_LIMIT_EXCEEDED")

        return CheckResult(True)


class AmountRangeLimit(LimitRule):

    # ИЗМЕНЕНО: добавлен конструктор диапазона суммы
    def __init__(self, minimum: Money, maximum: Money):

        if not isinstance(minimum, Money) or not isinstance(maximum, Money):
            raise DomainError("INVALID_CONFIG")

        # Проверяем совпадение валют
        minimum.same_currency(maximum)

        # Проверяем правильность диапазона
        if minimum.amount > maximum.amount:
            raise DomainError("INVALID_CONFIG")

        self._minimum = minimum

        # Максимум сохраняем через родительский класс
        super().__init__(maximum)

    # ИЗМЕНЕНО: проверяем попадание покупки в диапазон
    def check(self, context: LimitCheckContext) -> CheckResult:

        context.amount.same_currency(self._minimum)
        context.amount.same_currency(self.maximum)

        if (
            context.amount.amount < self._minimum.amount
            or context.amount.amount > self.maximum.amount
        ):
            return CheckResult(False, "AMOUNT_OUTSIDE_RANGE")

        return CheckResult(True)
