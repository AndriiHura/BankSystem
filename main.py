from account_base import BankAccount
from account_exceptions import InvalidOperationError, InsufficientFundsError, AccountFrozenError
from bank_enums import AccountStatus, AccountCurrency
from data_models import UserData


def demo_active_account():
    print("\nActive account demonstration")
    account = BankAccount(
        user_data=UserData(
            name="Andrey",
            surname="Gura",
            email="andrey@gmail.com",
            date_of_birth="11-11-1111",
            phone_number="+1 555 555 555",
        ),
        protected_balance=0,
        account_currency=AccountCurrency.EUR,
        account_status=AccountStatus.ACTIVE,
    )

    print("Initial account:", account)
    account.deposit(1000)
    print("After depositing 1000:", account.get_account_info())

    account.withdraw(102)
    print("After withdrawing 102:", account.get_account_info())

    account.withdraw(504)
    print("After withdrawing 504:", account.get_account_info())

    try:
        account.withdraw(1000)
    except InsufficientFundsError as error:
        print("Attempt to withdraw 1000:", error)

    try:
        account.deposit(-1000)
    except InvalidOperationError as error:
        print("Attempt to deposit -1000:", error)


def demo_frozen_account():
    print("\n\nFrozen account demonstration")

    account = BankAccount(
        user_data=UserData(
            name="Petr",
            surname="Petorov",
            email="petr@gmail.com",
            date_of_birth="11-11-1111",
            phone_number="+5 555 555",
        ),
        protected_balance=0,
        account_currency=AccountCurrency.EUR,
        account_status=AccountStatus.FROZEN,
    )
    print("Initial account:", account)

    print("Initial balance:", account.get_account_info())

    try:
        account.deposit(1000)
    except AccountFrozenError as error:
        print("Attempt to deposit 1000:", error)

    try:
        account.withdraw(102)
    except AccountFrozenError as error:
        print("Attempt to withdraw 102:", error)


if __name__ == "__main__":
    demo_active_account()
    demo_frozen_account()
