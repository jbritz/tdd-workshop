"""Bank domain model — manages accounts and inter-account transfers."""

import uuid

from banking.account import Account
from banking.exceptions import AccountNotFoundError, InsufficientFundsError, InvalidAmountError


class Bank:
    """A registry of accounts that also orchestrates transfers."""

    def __init__(self) -> None:
        self._accounts: dict[str, Account] = {}

    # ------------------------------------------------------------------
    # Account management
    # ------------------------------------------------------------------

    def create_account(self, owner: str) -> Account:
        """Create a new account for *owner* and return it.

        A unique account ID is generated automatically.
        """
        account_id = str(uuid.uuid4())
        account = Account(account_id=account_id, owner=owner)
        self._accounts[account_id] = account
        return account

    def get_account(self, account_id: str) -> Account:
        """Return the account with *account_id*.

        Raises:
            AccountNotFoundError: if no such account exists.
        """
        try:
            return self._accounts[account_id]
        except KeyError:
            raise AccountNotFoundError(account_id)

    def list_accounts(self) -> list[Account]:
        """Return all accounts held by this bank."""
        return list(self._accounts.values())

    # ------------------------------------------------------------------
    # Transfers
    # ------------------------------------------------------------------

    def transfer(self, from_id: str, to_id: str, amount: float) -> None:
        """Move *amount* from the account identified by *from_id* to *to_id*.

        Raises:
            AccountNotFoundError: if either account does not exist.
            InvalidAmountError: if *amount* is not strictly positive.
            InsufficientFundsError: if the source account has insufficient funds.
        """
        if amount <= 0:
            raise InvalidAmountError(amount)

        source = self.get_account(from_id)
        destination = self.get_account(to_id)

        if amount > source.balance:
            raise InsufficientFundsError(source.balance, amount)

        description_out = f"Transfer to {to_id}"
        description_in = f"Transfer from {from_id}"

        source._record_transfer_out(amount, description_out)
        destination._record_transfer_in(amount, description_in)
