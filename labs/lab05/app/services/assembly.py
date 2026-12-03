
from app.services.limits_service import LimitsService

# ИЗМЕНЕНО: добавлены импорты стандартных правил и Money
from app.domain.rules import TransactionLimit, DailyLimit
from app.support.types import money


def build_service():

    # ИЗМЕНЕНО: создаём стандартный набор правил здесь
    rules = [
        TransactionLimit(money("500")),
        DailyLimit(money("1000"))
    ]

    # ИЗМЕНЕНО: передаём готовые правила в сервис
    return LimitsService(rules)
