import math
import uuid
from abc import ABC, abstractmethod

from account_exceptions import (
    AccountClosedError,
    AccountFrozenError,
    InsufficientFundsError,
    InvalidOperationError,
)
from bank_enums import AccountCurrency, AccountStatus
from data_models import UserData


class AbstractAccount(ABC):
    @staticmethod
    def _to_finite_float(value: int | float) -> float:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise InvalidOperationError("Amount must be a finite number")
        try:
            number = float(value)
        except OverflowError as error:
            raise InvalidOperationError("Amount must be a finite number") from error
        if not math.isfinite(number):
            raise InvalidOperationError("Amount must be a finite number")
        return number

    def __init__(
        self,
        user_data: UserData,
        protected_balance: float | int,
        account_status: AccountStatus = AccountStatus.ACTIVE,
        account_uuid: str | uuid.UUID | None = None,
    ) -> None:
        initial_balance = self._to_finite_float(protected_balance)
        if initial_balance < 0:
            raise InvalidOperationError(
                "Initial balance cannot be negative and should be a number"
            )

        if account_uuid is not None and not isinstance(account_uuid, (str, uuid.UUID)):
            raise InvalidOperationError("Account uuid must be of UUID or str type")

        if not isinstance(user_data, UserData):
            raise InvalidOperationError("User data must be of UserData type")

        self.user_data = user_data
        self._protected_balance = initial_balance

        if account_uuid is None:
            self.uuid = uuid.uuid4()
        elif isinstance(account_uuid, uuid.UUID):
            self.uuid = account_uuid
        else:
            self.uuid = uuid.UUID(account_uuid)

        self.change_status(account_status)

    @property
    def account_status(self) -> AccountStatus:
        return self._account_status

    def change_status(self, status: AccountStatus) -> None:
        if not isinstance(status, AccountStatus):
            raise InvalidOperationError(
                "Account status must be ACTIVE, FROZEN, or CLOSED"
            )
        self._account_status = status

    @abstractmethod
    def deposit(self, amount: float | int) -> None:
        pass

    @abstractmethod
    def withdraw(self, amount: float | int) -> None:
        pass

    @abstractmethod
    def get_account_info(self) -> tuple[float, AccountCurrency]:
        pass


class BankAccount(AbstractAccount):
    def __init__(
        self,
        user_data: UserData,
        protected_balance: float | int,
        account_currency: AccountCurrency,
        account_status: AccountStatus = AccountStatus.ACTIVE,
        account_uuid: str | uuid.UUID | None = None,
    ) -> None:
        super().__init__(user_data, protected_balance, account_status, account_uuid)

        if not isinstance(account_currency, AccountCurrency):
            raise InvalidOperationError(
                "Account currency must be one of USD, EUR, RUB, KZT, CNY"
            )

        self.account_currency = account_currency

    @property
    def short_uuid(self) -> str:
        """Return the last four characters of the account UUID."""
        return self.uuid.hex[-4:]

    def _validate_account_status(self, operation: str) -> None:
        """Check whether the account status allows the operation."""
        if self.account_status is AccountStatus.ACTIVE:
            return
        if self.account_status is AccountStatus.FROZEN:
            raise AccountFrozenError(
                f"{operation.capitalize()} not allowed. Account is frozen"
            )
        if self.account_status is AccountStatus.CLOSED:
            raise AccountClosedError(
                f"{operation.capitalize()} not allowed. Account is closed"
            )
        raise InvalidOperationError("Operation not allowed: invalid account status")

    @staticmethod
    def _validate_amount(amount: int | float, operation: str) -> float:
        number = AbstractAccount._to_finite_float(amount)
        if number <= 0:
            raise InvalidOperationError(f"Cannot {operation} negative or zero amount")
        return number

    def deposit(self, amount: float | int) -> None:
        self._validate_account_status(operation="deposit")
        amount = self._validate_amount(amount, operation="deposit")

        new_balance = self._protected_balance + amount
        if not math.isfinite(new_balance):
            raise InvalidOperationError("Resulting balance must be finite")
        self._protected_balance = new_balance

    def withdraw(self, amount: float | int) -> None:
        self._validate_account_status(operation="withdraw")
        amount = self._validate_amount(amount, operation="withdraw")

        if amount > self._protected_balance:
            raise InsufficientFundsError("Cannot withdraw more than a current balance")

        self._protected_balance -= amount

    def get_account_info(self) -> tuple[float, AccountCurrency]:
        return self._protected_balance, self.account_currency

    def __str__(self) -> str:
        return (
            f"Account id: *{self.short_uuid}, "
            f"User data: {self.user_data.name} {self.user_data.surname}, "
            f"Currency: {self.account_currency.value}, "
            f"Status: {self.account_status.value}, "
            f"Protected Balance: {self._protected_balance}, "
            f"Account type: {self.__class__.__name__}"
        )
