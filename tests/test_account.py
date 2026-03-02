"""Tests for the Account class.

TDD Red → Green → Refactor cycle demonstrated here:
  1. A failing test is written first (Red).
  2. The minimum code to make it pass is written (Green).
  3. The code is cleaned up without changing behaviour (Refactor).
"""

import pytest

from banking.account import Account
from banking.exceptions import InsufficientFundsError, InvalidAmountError
from banking.transaction import TransactionType


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def account() -> Account:
    return Account(account_id="ACC-001", owner="Alice")


# ---------------------------------------------------------------------------
# Construction
# ---------------------------------------------------------------------------


class TestAccountCreation:
    def test_new_account_has_zero_balance(self, account: Account) -> None:
        assert account.balance == 0.0

    def test_account_stores_owner(self, account: Account) -> None:
        assert account.owner == "Alice"

    def test_account_stores_id(self, account: Account) -> None:
        assert account.account_id == "ACC-001"

    def test_new_account_has_empty_transaction_history(self, account: Account) -> None:
        assert account.get_transactions() == []


# ---------------------------------------------------------------------------
# Deposits
# ---------------------------------------------------------------------------


class TestDeposit:
    def test_deposit_increases_balance(self, account: Account) -> None:
        account.deposit(100.0)
        assert account.balance == 100.0

    def test_multiple_deposits_accumulate(self, account: Account) -> None:
        account.deposit(50.0)
        account.deposit(30.0)
        assert account.balance == 80.0

    def test_deposit_records_transaction(self, account: Account) -> None:
        account.deposit(200.0)
        transactions = account.get_transactions()
        assert len(transactions) == 1
        assert transactions[0].type == TransactionType.DEPOSIT
        assert transactions[0].amount == 200.0

    def test_deposit_zero_raises_invalid_amount(self, account: Account) -> None:
        with pytest.raises(InvalidAmountError):
            account.deposit(0)

    def test_deposit_negative_raises_invalid_amount(self, account: Account) -> None:
        with pytest.raises(InvalidAmountError):
            account.deposit(-10.0)


# ---------------------------------------------------------------------------
# Withdrawals
# ---------------------------------------------------------------------------


class TestWithdrawal:
    def test_withdrawal_decreases_balance(self, account: Account) -> None:
        account.deposit(100.0)
        account.withdraw(40.0)
        assert account.balance == 60.0

    def test_withdrawal_records_transaction(self, account: Account) -> None:
        account.deposit(100.0)
        account.withdraw(40.0)
        transactions = account.get_transactions()
        assert transactions[-1].type == TransactionType.WITHDRAWAL
        assert transactions[-1].amount == 40.0

    def test_withdrawal_exceeding_balance_raises_insufficient_funds(
        self, account: Account
    ) -> None:
        account.deposit(50.0)
        with pytest.raises(InsufficientFundsError):
            account.withdraw(100.0)

    def test_withdrawal_exact_balance_empties_account(self, account: Account) -> None:
        account.deposit(75.0)
        account.withdraw(75.0)
        assert account.balance == 0.0

    def test_withdrawal_zero_raises_invalid_amount(self, account: Account) -> None:
        with pytest.raises(InvalidAmountError):
            account.withdraw(0)

    def test_withdrawal_negative_raises_invalid_amount(self, account: Account) -> None:
        with pytest.raises(InvalidAmountError):
            account.withdraw(-5.0)

    def test_insufficient_funds_error_carries_balance_and_amount(
        self, account: Account
    ) -> None:
        account.deposit(30.0)
        with pytest.raises(InsufficientFundsError) as exc_info:
            account.withdraw(50.0)
        assert exc_info.value.balance == 30.0
        assert exc_info.value.amount == 50.0


# ---------------------------------------------------------------------------
# Transaction history
# ---------------------------------------------------------------------------


class TestTransactionHistory:
    def test_transactions_are_returned_in_order(self, account: Account) -> None:
        account.deposit(100.0)
        account.deposit(50.0)
        account.withdraw(20.0)
        types = [t.type for t in account.get_transactions()]
        assert types == [
            TransactionType.DEPOSIT,
            TransactionType.DEPOSIT,
            TransactionType.WITHDRAWAL,
        ]

    def test_get_transactions_returns_a_copy(self, account: Account) -> None:
        account.deposit(100.0)
        snapshot = account.get_transactions()
        snapshot.clear()  # mutating the snapshot should not affect the account
        assert len(account.get_transactions()) == 1
