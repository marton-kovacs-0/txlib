from decimal import Decimal
from typing import Protocol

from txlib.models import Currency, Money, Transaction


class Repository(Protocol):
    def add(self, transaction: Transaction) -> None: ...
    def all(self) -> list[Transaction]: ...
    def totals_by_recipient(self) -> dict[tuple[str, Currency], Money]: ...
    def totals_by_currency(self) -> dict[Currency, Money]: ...


class InMemoryRepository:
    def __init__(self) -> None:
        self.transactions: list[Transaction] = []

    def add(self, transaction: Transaction) -> None:
        self.transactions.append(transaction)

    def all(self) -> list[Transaction]:
        return self.transactions.copy()

    def totals_by_recipient(self) -> dict[tuple[str, Currency], Money]:
        totals: dict[tuple[str, Currency], Money] = {}

        for transaction in self.transactions:
            key = transaction.recipient, transaction.money.currency
            value = transaction.money
            totals[key] = totals.get(key, Money(Decimal("0"), transaction.money.currency)) + value

        return totals

    def totals_by_currency(self) -> dict[Currency, Money]:
        totals: dict[Currency, Money] = {}

        for transaction in self.transactions:
            key = transaction.money.currency
            value = transaction.money
            totals[key] = totals.get(key, Money(Decimal("0"), transaction.money.currency)) + value

        return totals
