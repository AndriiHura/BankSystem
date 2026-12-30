import math
import uuid
from typing import Any

from account_base import BankAccount
from account_exceptions import InvalidOperationError, InsufficientFundsError
from bank_enums import AccountCurrency, AccountStatus, InvestmentType
from data_models import UserData


class SavingsAccount(BankAccount):
    @staticmethod
    def _validate_field(amount: int | float, field: str) -> float:
        number = BankAccount._to_finite_float(amount)
        if number <= 0:
            raise InvalidOperationError(f"{field} has to be greater than 0")
        return number

    def __init__(
        self,
        user_data: UserData,
        protected_balance: float | int,
        account_currency: AccountCurrency,
        min_balance: float | int,
        monthly_interest: float | int,
        account_status: AccountStatus = AccountStatus.ACTIVE,
        account_uuid: str | uuid.UUID | None = None,
    ) -> None:
        super().__init__(user_data, protected_balance, account_currency, account_status, account_uuid)
        self.min_balance = self._validate_field(min_balance, "min_balance")
        monthly_interest = self._validate_field(monthly_interest, "monthly_interest")

        # Considering we pass monthly interest as 1 to inf %
        self.monthly_interest = monthly_interest / 100

    def apply_monthly_interest(self):
        self._validate_account_status(operation="apply_monthly_interest")
        new_balance = self._protected_balance + self._protected_balance * self.monthly_interest
        if not math.isfinite(new_balance):
            raise InvalidOperationError("Resulting balance must be finite")
        self._protected_balance = new_balance

    def withdraw(self, amount: float | int) -> None:
        self._validate_account_status(operation="withdraw")
        self._validate_amount(amount, operation="withdraw")

        if self._protected_balance - amount < self.min_balance:
            raise InsufficientFundsError("Cannot withdraw because of minimal balance restriction")

        self._protected_balance -= amount

    def get_account_info(self) -> dict[str, Any]:
        info = super().get_account_info()
        info["min_balance"] = self.min_balance
        info["monthly_interest"] = self.monthly_interest
        return info

    def __str__(self) -> str:
        info = super().__str__()
        info += f", min_balance: {self.min_balance}, monthly_interest: {self.monthly_interest}"
        return info


class PremiumAccount(BankAccount):
    def __init__(
        self,
        user_data: UserData,
        protected_balance: float | int,
        account_currency: AccountCurrency,
        account_status: AccountStatus = AccountStatus.ACTIVE,
        account_uuid: str | uuid.UUID | None = None,
    ) -> None:
        super().__init__(user_data, protected_balance, account_currency, account_status, account_uuid)
        self.increased_limits = True
        self.overdraft_available = True
        self.fixed_commisions = True

    def withdraw(self, amount: float | int) -> None:
        self._validate_account_status(operation="withdraw")
        amount = self._validate_amount(amount, operation="withdraw")

        new_balance = self._protected_balance - amount
        if not math.isfinite(new_balance):
            raise InvalidOperationError("Resulting balance must be finite")
        self._protected_balance = new_balance

    def get_account_info(self) -> dict[str, Any]:
        info = super().get_account_info()
        info["increased_limits"] = self.increased_limits
        info["overdraft_available"] = self.overdraft_available
        info["fixed_commisions"] = self.fixed_commisions
        return info

    def __str__(self) -> str:
        info = super().__str__()
        info += (f", increased_limits: {self.increased_limits}, overdraft_available: {self.overdraft_available}, "
                 f"fixed_commisions: {self.fixed_commisions}")
        return info


class InvestmentAccount(BankAccount):
    def __init__(
        self,
        user_data: UserData,
        protected_balance: float | int,
        account_currency: AccountCurrency,
        account_status: AccountStatus = AccountStatus.ACTIVE,
        account_uuid: str | uuid.UUID | None = None,
    ) -> None:
        super().__init__(user_data, protected_balance, account_currency, account_status, account_uuid)
        self.portfolio: dict[InvestmentType, float] = {}

    def withdraw(self, amount: float | int) -> None:
        super().withdraw(amount)

    def invest(self, asset_type: InvestmentType, amount: float | int) -> None:
        self._validate_account_status(operation="invest")
        if not isinstance(asset_type, InvestmentType):
            raise InvalidOperationError("Invalid investment asset type")
        amount = self._validate_amount(amount, operation="invest")
        if amount > self._protected_balance:
            raise InsufficientFundsError("Cannot invest more than the current balance")

        new_asset_balance = self.portfolio.get(asset_type, 0.0) + amount
        # Reuse the finite-number validation before changing either balance.
        new_asset_balance = self._to_finite_float(new_asset_balance)
        self._protected_balance -= amount
        self.portfolio[asset_type] = new_asset_balance

    def project_yearly_growth(self, growth_rates: dict[InvestmentType, float | int]) -> float:
        if not isinstance(growth_rates, dict):
            raise InvalidOperationError("Growth rates must be a dictionary")

        growth = 0.0
        for asset_type, amount in self.portfolio.items():
            if asset_type not in growth_rates:
                raise InvalidOperationError(f"Missing growth rate for {asset_type.value}")
            rate = self._to_finite_float(growth_rates[asset_type])
            growth = self._to_finite_float(growth + amount * rate)
        return growth

    def get_account_info(self) -> dict[str, Any]:
        info = super().get_account_info()
        info["portfolio"] = self.portfolio.copy()
        return info

    def __str__(self) -> str:
        portfolio = ", ".join(
            f"{asset_type.value}: {amount}"
            for asset_type, amount in self.portfolio.items()
        )
        return f"{super().__str__()}, portfolio: {{{portfolio}}}"


