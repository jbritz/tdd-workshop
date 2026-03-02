"""Account domain model."""

from banking.exceptions import InsufficientFundsError, InvalidAmountError
from banking.transaction import Transaction, TransactionType


class Account:
    """A bank account that tracks balance and transaction history."""

    def __init__(self, account_id: str, owner: str) -> None:
        self._account_id = account_id
        self._owner = owner
        self._balance: float = 0.0
        self._transactions: list[Transaction] = []

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def account_id(self) -> str:
        return self._account_id

    @property
    def owner(self) -> str:
        return self._owner

    @property
    def balance(self) -> float:
        return self._balance

    # ------------------------------------------------------------------
    # Commands
    # ------------------------------------------------------------------

    def deposit(self, amount: float) -> None:
        """Credit *amount* to this account.

        Raises:
            InvalidAmountError: if *amount* is not strictly positive.
        """
        self._validate_positive(amount)
        self._balance += amount
        self._transactions.append(Transaction(type=TransactionType.DEPOSIT, amount=amount))

    def withdraw(self, amount: float) -> None:
        """Debit *amount* from this account.

        Raises:
            InvalidAmountError: if *amount* is not strictly positive.
            InsufficientFundsError: if the account does not hold enough funds.
        """
        self._validate_positive(amount)
        if amount > self._balance:
            raise InsufficientFundsError(self._balance, amount)
        self._balance -= amount
        self._transactions.append(Transaction(type=TransactionType.WITHDRAWAL, amount=amount))

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------

    def get_transactions(self) -> list[Transaction]:
        """Return an unmodifiable snapshot of the transaction history."""
        return list(self._transactions)

    def __repr__(self) -> str:
        return f"Account(id={self._account_id!r}, owner={self._owner!r}, balance={self._balance:.2f})"

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _validate_positive(amount: float) -> None:
        if amount <= 0:
            raise InvalidAmountError(amount)

    # ------------------------------------------------------------------
    # Package-private helpers used by Bank
    # ------------------------------------------------------------------

    def _record_transfer_out(self, amount: float, description: str = "") -> None:
        self._balance -= amount
        self._transactions.append(
            Transaction(type=TransactionType.TRANSFER_OUT, amount=amount, description=description)
        )

    def _record_transfer_in(self, amount: float, description: str = "") -> None:
        self._balance += amount
        self._transactions.append(
            Transaction(type=TransactionType.TRANSFER_IN, amount=amount, description=description)
        )
