from app.domain.rules import TransactionLimit, DailyLimit
from app.support.types import money

_DEFAULT_RULES = [TransactionLimit(money("500")), DailyLimit(money("1000"))]


from collections.abc import Iterable

from app.domain.limits import LimitCheckContext
from app.domain.rules import LimitRule
from app.support.types import CheckResult

# ИЗМЕНЕНО: добавлен импорт для обработки ошибок
from app.support.errors import DomainError


# ИЗМЕНЕНО: удалён _DEFAULT_RULES.
# Теперь стандартные правила создаются в assembly.py.


class LimitsService:
    def __init__(self, rules: Iterable[LimitRule]):
        # ИЗМЕНЕНО: проверяем переданный набор правил
        if rules is None:
            raise DomainError("INVALID_CONFIG")

        if not isinstance(rules, Iterable):
            raise DomainError("INVALID_CONFIG")

        # ИЗМЕНЕНО: сохраняем переданные правила,
        # а не используем стандартные _DEFAULT_RULES
        self._rules = tuple(rules)

        # ИЗМЕНЕНО: проверяем тип каждого правила
        if not all(isinstance(rule, LimitRule) for rule in self._rules):
            raise DomainError("INVALID_CONFIG")

    def check(self, context: LimitCheckContext) -> CheckResult:
        # ИЗМЕНЕНО: проверяем тип контекста
        if not isinstance(context, LimitCheckContext):
            raise DomainError("INVALID_CONTEXT")

        # ИЗМЕНЕНО: последовательно проверяем все правила
        for rule in self._rules:
            result = rule.check(context)

            # Проверяем правильность результата
            if not isinstance(result, CheckResult):
                raise DomainError("INVALID_RESULT")

            # Возвращаем первый отказ
            if not result.allowed:
                return result

        # Если все правила пройдены, разрешаем операцию
        return CheckResult(True)

    def check_many(self, contexts):
        # ИЗМЕНЕНО: проверяем несколько контекстов
        # и возвращаем кортеж результатов
        return tuple(self.check(context) for context in contexts)

    def first_denial(self, contexts):
        # ИЗМЕНЕНО: ищем первую запрещённую операцию
        for index, context in enumerate(contexts):
            result = self.check(context)

            # Возвращаем индекс операции и результат проверки
            if not result.allowed:
                return index, result

        # Если отказов нет, возвращаем None
        return None


# БЕЗ ИЗМЕНЕНИЙ
def check_values(service, amount, spent_today, spent_month, contactless=False):
    context = LimitCheckContext(amount, spent_today, spent_month, contactless)
    return service.check(context)


# БЕЗ ИЗМЕНЕНИЙ
def projected_values(amount, spent_today, spent_month, contactless=False):
    return LimitCheckContext(amount, spent_today, spent_month, contactless).projected_today()

