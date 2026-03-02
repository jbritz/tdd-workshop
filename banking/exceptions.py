"""Custom exceptions for the banking system."""


class InsufficientFundsError(Exception):
    """Raised when a withdrawal or transfer would result in a negative balance."""

    def __init__(self, balance: float, amount: float) -> None:
        self.balance = balance
        self.amount = amount
        super().__init__(
            f"Insufficient funds: balance is {balance:.2f}, attempted to withdraw {amount:.2f}"
        )


class AccountNotFoundError(Exception):
    """Raised when an account with the given ID does not exist."""

    def __init__(self, account_id: str) -> None:
        self.account_id = account_id
        super().__init__(f"Account not found: {account_id}")


class InvalidAmountError(Exception):
    """Raised when a deposit or withdrawal amount is not a positive number."""

    def __init__(self, amount: float) -> None:
        self.amount = amount
        super().__init__(f"Amount must be positive, got: {amount}")
