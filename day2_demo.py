from account_exceptions import InsufficientFundsError
from bank_enums import AccountCurrency, InvestmentType
from data_models import UserData
from special_accounts import InvestmentAccount, PremiumAccount, SavingsAccount


def demo_savings(user: UserData) -> None:
    print("\n--- Savings accounts ---")
    first = SavingsAccount(user_data=user, protected_balance=1000, account_currency=AccountCurrency.USD,
                           min_balance=200, monthly_interest=2)
    second = SavingsAccount(user_data=user, protected_balance=500, account_currency=AccountCurrency.EUR,
                            min_balance=100, monthly_interest=1)

    first.apply_monthly_interest()
    first.withdraw(300)
    second.deposit(100)
    print(first)
    print(second.get_account_info())

    try:
        first.withdraw(600)
    except InsufficientFundsError as error:
        print("Minimum balance restriction:", error)


def demo_premium(user: UserData) -> None:
    print("\n--- Premium accounts ---")
    first = PremiumAccount(user_data=user, protected_balance=500, account_currency=AccountCurrency.USD)
    second = PremiumAccount(user_data=user, protected_balance=1000, account_currency=AccountCurrency.EUR)

    first.withdraw(600)  # Uses the overdraft.
    second.deposit(200)
    second.withdraw(300)
    print(first)
    print(second.get_account_info())


def demo_investment(user: UserData) -> None:
    print("\n--- Investment accounts ---")
    first = InvestmentAccount(user_data=user, protected_balance=2000, account_currency=AccountCurrency.USD)
    second = InvestmentAccount(user_data=user, protected_balance=1000, account_currency=AccountCurrency.EUR)
    growth_rates = {
        InvestmentType.STOCK: 0.10,
        InvestmentType.BOND: 0.04,
        InvestmentType.ETF: 0.07,
    }

    first.invest(InvestmentType.STOCK, 500)
    first.invest(InvestmentType.BOND, 300)
    first.invest(InvestmentType.ETF, 200)
    first.withdraw(100)
    second.invest(InvestmentType.ETF, 400)

    for account in (first, second):
        print(account)
        print("Account info:", account.get_account_info())
        print("Projected yearly growth:", account.project_yearly_growth(growth_rates))

    try:
        second.invest(InvestmentType.STOCK, 1000)
    except InsufficientFundsError as error:
        print("Insufficient funds for investment:", error)


if __name__ == "__main__":
    user = UserData(name="Andrey", surname="Gura", email="andrey@example.com", date_of_birth="01-01-2000",
                    phone_number="+1 555 555 555")
    demo_savings(user)
    demo_premium(user)
    demo_investment(user)
