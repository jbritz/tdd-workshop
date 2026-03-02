"""Transaction value object."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum


class TransactionType(str, Enum):
    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"
    TRANSFER_IN = "transfer_in"
    TRANSFER_OUT = "transfer_out"


@dataclass(frozen=True)
class Transaction:
    """An immutable record of a single account operation."""

    type: TransactionType
    amount: float
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    description: str = ""

    def __str__(self) -> str:
        return (
            f"{self.timestamp.strftime('%Y-%m-%d %H:%M:%S')} "
            f"{self.type.value:>12}  {self.amount:>10.2f}"
            + (f"  {self.description}" if self.description else "")
        )
