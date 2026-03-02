"""Tests for the Bank class.

Covers account creation, retrieval, and inter-account transfers.
"""

import pytest

from banking.bank import Bank
from banking.exceptions import AccountNotFoundError, InsufficientFundsError, InvalidAmountError
from banking.transaction import TransactionType


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def bank() -> Bank:
    return Bank()


@pytest.fixture
def bank_with_accounts(bank: Bank):
    alice = bank.create_account("Alice")
    bob = bank.create_account("Bob")
    return bank, alice, bob


# ---------------------------------------------------------------------------
# Account management
# ---------------------------------------------------------------------------


class TestAccountManagement:
    def test_create_account_returns_account(self, bank: Bank) -> None:
        account = bank.create_account("Alice")
        assert account.owner == "Alice"

    def test_create_account_generates_unique_ids(self, bank: Bank) -> None:
        a1 = bank.create_account("Alice")
        a2 = bank.create_account("Bob")
        assert a1.account_id != a2.account_id

    def test_get_account_returns_same_object(self, bank: Bank) -> None:
        created = bank.create_account("Alice")
        fetched = bank.get_account(created.account_id)
        assert fetched is created

    def test_get_nonexistent_account_raises_account_not_found(self, bank: Bank) -> None:
        with pytest.raises(AccountNotFoundError):
            bank.get_account("does-not-exist")

    def test_account_not_found_error_carries_id(self, bank: Bank) -> None:
        with pytest.raises(AccountNotFoundError) as exc_info:
            bank.get_account("ghost-id")
        assert exc_info.value.account_id == "ghost-id"

    def test_list_accounts_returns_all_created_accounts(self, bank: Bank) -> None:
        bank.create_account("Alice")
        bank.create_account("Bob")
        assert len(bank.list_accounts()) == 2

    def test_new_bank_has_no_accounts(self, bank: Bank) -> None:
        assert bank.list_accounts() == []


# ---------------------------------------------------------------------------
# Transfers
# ---------------------------------------------------------------------------


class TestTransfer:
    def test_transfer_moves_funds_between_accounts(self, bank_with_accounts) -> None:
        bank, alice, bob = bank_with_accounts
        alice.deposit(200.0)
        bank.transfer(alice.account_id, bob.account_id, 80.0)
        assert alice.balance == 120.0
        assert bob.balance == 80.0

    def test_transfer_records_transfer_out_on_source(self, bank_with_accounts) -> None:
        bank, alice, bob = bank_with_accounts
        alice.deposit(100.0)
        bank.transfer(alice.account_id, bob.account_id, 40.0)
        transfer_out_txns = [
            t for t in alice.get_transactions() if t.type == TransactionType.TRANSFER_OUT
        ]
        assert len(transfer_out_txns) == 1
        assert transfer_out_txns[0].amount == 40.0

    def test_transfer_records_transfer_in_on_destination(self, bank_with_accounts) -> None:
        bank, alice, bob = bank_with_accounts
        alice.deposit(100.0)
        bank.transfer(alice.account_id, bob.account_id, 40.0)
        transfer_in_txns = [
            t for t in bob.get_transactions() if t.type == TransactionType.TRANSFER_IN
        ]
        assert len(transfer_in_txns) == 1
        assert transfer_in_txns[0].amount == 40.0

    def test_transfer_with_insufficient_funds_raises_error(self, bank_with_accounts) -> None:
        bank, alice, bob = bank_with_accounts
        alice.deposit(30.0)
        with pytest.raises(InsufficientFundsError):
            bank.transfer(alice.account_id, bob.account_id, 100.0)

    def test_transfer_insufficient_funds_does_not_alter_balances(
        self, bank_with_accounts
    ) -> None:
        bank, alice, bob = bank_with_accounts
        alice.deposit(30.0)
        with pytest.raises(InsufficientFundsError):
            bank.transfer(alice.account_id, bob.account_id, 100.0)
        assert alice.balance == 30.0
        assert bob.balance == 0.0

    def test_transfer_zero_raises_invalid_amount(self, bank_with_accounts) -> None:
        bank, alice, bob = bank_with_accounts
        alice.deposit(100.0)
        with pytest.raises(InvalidAmountError):
            bank.transfer(alice.account_id, bob.account_id, 0)

    def test_transfer_negative_raises_invalid_amount(self, bank_with_accounts) -> None:
        bank, alice, bob = bank_with_accounts
        alice.deposit(100.0)
        with pytest.raises(InvalidAmountError):
            bank.transfer(alice.account_id, bob.account_id, -10.0)

    def test_transfer_from_nonexistent_account_raises_account_not_found(
        self, bank_with_accounts
    ) -> None:
        bank, alice, bob = bank_with_accounts
        with pytest.raises(AccountNotFoundError):
            bank.transfer("no-such-account", bob.account_id, 10.0)

    def test_transfer_to_nonexistent_account_raises_account_not_found(
        self, bank_with_accounts
    ) -> None:
        bank, alice, bob = bank_with_accounts
        alice.deposit(100.0)
        with pytest.raises(AccountNotFoundError):
            bank.transfer(alice.account_id, "no-such-account", 10.0)

    def test_transfer_full_balance_empties_source(self, bank_with_accounts) -> None:
        bank, alice, bob = bank_with_accounts
        alice.deposit(55.0)
        bank.transfer(alice.account_id, bob.account_id, 55.0)
        assert alice.balance == 0.0
        assert bob.balance == 55.0
