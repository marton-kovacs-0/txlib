from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import StrEnum


class Currency(StrEnum):
    """The currency codes txlib accepts for a monetary amount."""

    EUR = "EUR"
    USD = "USD"
    GBP = "GBP"
    JPY = "JPY"
    CAD = "CAD"
    HUF = "HUF"


@dataclass(frozen=True, slots=True)
class Money:
    """An immutable monetary amount tied to a specific currency."""

    amount: Decimal
    currency: Currency

    def __post_init__(self) -> None:
        """Validate the amount and currency after construction.

        Raises:
            TypeError: If ``amount`` is not a Decimal or ``currency`` is not a Currency.
            ValueError: If ``amount`` is NaN, infinite, or negative.
        """
        if not isinstance(self.amount, Decimal):
            raise TypeError("amount must be a Decimal")
        if not isinstance(self.currency, Currency):
            raise TypeError("currency must be a Currency")
        if self.amount.is_nan():
            raise ValueError("amount cannot be NaN")
        if not self.amount.is_finite():
            raise ValueError("amount cannot be infinite")
        if self.amount < 0:
            raise ValueError("amount must not be negative")

    def __str__(self) -> str:
        """Format as "1,234.50 EUR" (two decimals, thousands separator)."""
        return f"{self.amount:,.2f} {self.currency}"

    def __add__(self, other: Money) -> Money:
        """Add two Money values of the same currency.

        Raises:
            ValueError: If ``other`` is in a different currency.
        """
        if not isinstance(other, Money):
            return NotImplemented
        if other.currency != self.currency:
            raise ValueError(f"cannot add {self.currency} to {other.currency}")
        return Money(self.amount + other.amount, self.currency)

    def __mul__(self, factor: int | Decimal) -> Money:
        """Scale the amount by ``factor``, returning a new Money.

        Raises:
            ValueError: If the resulting amount would be negative.
        """
        if isinstance(factor, bool) or not isinstance(factor, int | Decimal):
            return NotImplemented
        return Money(self.amount * factor, self.currency)

    __rmul__ = __mul__


@dataclass(frozen=True, slots=True)
class Transaction:
    timestamp: datetime
    money: Money
    recipient: str

    def __post_init__(self) -> None:
        """Validate the timestamp, money, and recipient after construction.
        Raises TypeError if:
        timestamp is not datetime, money is not Money, recipient is not a string.
        """
        if not isinstance(self.timestamp, datetime):
            raise TypeError("timestamp must be in datetime format")
        if not isinstance(self.money, Money):
            raise TypeError("money must be an instance of Money")
        if not isinstance(self.recipient, str):
            raise TypeError("recipient must be a string")

    def is_large(self, threshold: Decimal = Decimal("1000")) -> bool:
        """Return whether the amount reaches ``threshold`` (inclusive)."""
        return self.money.amount >= threshold

    def __lt__(self, other: Transaction) -> bool:
        """Order transactions chronologically, by ``timestamp``."""
        return self.timestamp < other.timestamp
