class InvalidOperationError(Exception):
    pass


class AccountFrozenError(Exception):
    pass


class AccountClosedError(Exception):
    pass


class InsufficientFundsError(Exception):
    pass