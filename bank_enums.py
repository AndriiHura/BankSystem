import enum


class AccountStatus(enum.Enum):
    ACTIVE = "active"
    FROZEN = "frozen"
    CLOSED = "closed"


class AccountCurrency(enum.Enum):
    USD = "USD"
    EUR = "EUR"
    RUB = "RUB"
    KZT = "KZT"
    CNY = "CNY"


class InvestmentType(enum.Enum):
    STOCK = "stocks"
    BOND = "bonds"
    ETF = "etf"
