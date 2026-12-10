from datetime import datetime
from decimal import Decimal

from txlib.models import Currency, Money, Transaction
from txlib.repository import InMemoryRepository


def make_transaction(day: int, amount: str, currency: Currency, recipient: str) -> Transaction:
    return Transaction(datetime(2024, 1, day), Money(Decimal(amount), currency), recipient)


def test_empty_repository_returns_empty_collections() -> None:
    repo = InMemoryRepository()
    assert repo.all() == []
    assert repo.totals_by_recipient() == {}
    assert repo.totals_by_currency() == {}


def test_add_and_all_preserve_insertion_order() -> None:
    repo = InMemoryRepository()
    first = make_transaction(1, "10.00", Currency.GBP, "Amazon")
    second = make_transaction(2, "20.00", Currency.USD, "Starbucks")

    repo.add(first)
    repo.add(second)

    assert repo.all() == [first, second]


def test_all_returns_a_copy_not_the_internal_list() -> None:
    repo = InMemoryRepository()
    repo.add(make_transaction(1, "10.00", Currency.GBP, "Amazon"))

    returned = repo.all()
    returned.append(make_transaction(2, "20.00", Currency.USD, "Starbucks"))

    assert len(repo.all()) == 1


def test_totals_by_recipient_sums_same_recipient_and_currency() -> None:
    repo = InMemoryRepository()
    repo.add(make_transaction(1, "100.00", Currency.GBP, "Amazon"))
    repo.add(make_transaction(2, "50.00", Currency.GBP, "Amazon"))

    totals = repo.totals_by_recipient()

    assert totals == {("Amazon", Currency.GBP): Money(Decimal("150.00"), Currency.GBP)}


def test_totals_by_recipient_keeps_different_currencies_separate() -> None:
    repo = InMemoryRepository()
    repo.add(make_transaction(1, "100.00", Currency.GBP, "Amazon"))
    repo.add(make_transaction(2, "20.00", Currency.USD, "Amazon"))

    totals = repo.totals_by_recipient()

    assert totals == {
        ("Amazon", Currency.GBP): Money(Decimal("100.00"), Currency.GBP),
        ("Amazon", Currency.USD): Money(Decimal("20.00"), Currency.USD),
    }


def test_totals_by_recipient_keeps_different_recipients_separate() -> None:
    repo = InMemoryRepository()
    repo.add(make_transaction(1, "100.00", Currency.GBP, "Amazon"))
    repo.add(make_transaction(2, "50.00", Currency.GBP, "Starbucks"))

    totals = repo.totals_by_recipient()

    assert totals == {
        ("Amazon", Currency.GBP): Money(Decimal("100.00"), Currency.GBP),
        ("Starbucks", Currency.GBP): Money(Decimal("50.00"), Currency.GBP),
    }


def test_totals_by_currency_sums_across_recipients() -> None:
    repo = InMemoryRepository()
    repo.add(make_transaction(1, "100.00", Currency.GBP, "Amazon"))
    repo.add(make_transaction(2, "50.00", Currency.GBP, "Starbucks"))
    repo.add(make_transaction(3, "20.00", Currency.USD, "Amazon"))

    totals = repo.totals_by_currency()

    assert totals == {
        Currency.GBP: Money(Decimal("150.00"), Currency.GBP),
        Currency.USD: Money(Decimal("20.00"), Currency.USD),
    }
