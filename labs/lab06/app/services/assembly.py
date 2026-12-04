from app.domain.rules import TransactionLimit, DailyLimit, ContactlessLimit
from app.services.limits_service import LimitsService
from app.support.types import money


def build_service():
    return LimitsService([TransactionLimit(money("500")), DailyLimit(money("1000")),ContactlessLimit(money("50"))])
