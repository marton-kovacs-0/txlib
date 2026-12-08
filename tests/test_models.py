from dataclasses import FrozenInstanceError
from datetime import datetime
from decimal import Decimal

import pytest

from txlib.models import Currency, Money, Transaction


def test_rejects_invalid_amount_type() -> None:
    with pytest.raises(TypeError, match="amount must be a Decimal"):
        Money(1.00, Currency.EUR)


def test_rejects_negative_amount() -> None:
    with pytest.raises(ValueError, match="amount must not be negative"):
        Money(Decimal("-1"), Currency.EUR)


def test_valid_currency_type_does_not_cause_error() -> None:
    money = Money(Decimal("100"), Currency.EUR)
    assert money.currency is Currency.EUR


def test_raises_type_error_with_invalid_currency() -> None:
    with pytest.raises(TypeError, match="currency must be a Currency"):
        Money(Decimal("100"), "EUR")


def test_raises_value_error_with_nan() -> None:
    with pytest.raises(ValueError, match="NaN"):
        Money(Decimal("nan"), Currency.EUR)


def test_raises_value_error_with_snan() -> None:
    with pytest.raises(ValueError, match="NaN"):
        Money(Decimal("snan"), Currency.EUR)


def test_raises_value_error_with_infinity() -> None:
    with pytest.raises(ValueError, match="infinite"):
        Money(Decimal("Infinity"), Currency.EUR)


def test_raises_value_error_with_negative_infinity() -> None:
    with pytest.raises(ValueError, match="infinite"):
        Money(Decimal("-Infinity"), Currency.EUR)


def test_money_successfully_instantiated_with_zero_amount_and_valid_currency() -> None:
    money = Money(Decimal("0"), Currency.EUR)
    assert money.amount == Decimal("0")
    assert money.currency == Currency.EUR


def test_amount_accepts_value_with_more_than_two_decimal_places() -> None:
    money = Money(Decimal("10.1234"), Currency.EUR)
    assert money.amount == Decimal("10.1234")


def test_amount_assignment_raises_frozen_instance_error() -> None:
    money = Money(Decimal("10"), Currency.EUR)

    with pytest.raises(FrozenInstanceError):
        money.amount = Decimal("20")


def test_two_instances_are_equal_with_equal_values() -> None:
    money1 = Money(Decimal("100.0"), Currency.EUR)
    money2 = Money(Decimal("100"), Currency.EUR)
    assert money1 == money2


def test_str_returns_valid_formatted_string() -> None:
    money = Money(Decimal("1234.5"), Currency.EUR)
    assert str(money) == "1,234.50 EUR"


def test_str_representation_rounds_to_two_decimal_places() -> None:
    money = Money(Decimal("100.123"), Currency.EUR)
    assert str(money) == "100.12 EUR"


def test_successfully_adds_two_amounts_with_the_same_currency() -> None:
    money1 = Money(Decimal("100"), Currency.EUR)
    money2 = Money(Decimal("150"), Currency.EUR)
    money3 = money1 + money2
    assert money3.amount == Decimal("250")
    assert money3.currency == Currency.EUR


def test_adding_different_currencies_raises_value_error() -> None:
    money1 = Money(Decimal("100"), Currency.EUR)
    money2 = Money(Decimal("150"), Currency.HUF)
    with pytest.raises(ValueError, match="cannot add EUR to HUF"):
        money1 + money2


def test_adding_different_type_to_money_raises_type_error() -> None:
    money = Money(Decimal("100"), Currency.EUR)
    with pytest.raises(TypeError):
        money + 5


def test_successful_multiplication_with_positive_int_factor() -> None:
    money1 = Money(Decimal("100"), Currency.EUR)
    money2 = money1 * 2
    assert money2.amount == Decimal("200")
    assert money2.currency == Currency.EUR


def test_successful_multiplication_with_decimal_factor() -> None:
    money1 = Money(Decimal("100"), Currency.EUR)
    money2 = money1 * Decimal("2")
    assert money2.amount == Decimal("200")
    assert money2.currency == Currency.EUR


def test_successful_multiplication_with_zero_factor() -> None:
    money1 = Money(Decimal("100"), Currency.EUR)
    money2 = money1 * 0
    assert money2.amount == Decimal("0")
    assert money2.currency == Currency.EUR


def test_rejects_new_instance_with_negative_factor() -> None:
    money1 = Money(Decimal("100"), Currency.EUR)
    with pytest.raises(ValueError, match="amount must not be negative"):
        money1 * -1


def test_successful_multiplication_regardless_of_factor_position() -> None:
    money = Money(Decimal("100"), Currency.EUR)
    assert money * 10 == 10 * money


@pytest.mark.parametrize("factor", [10.1, "str", True])
def test_raises_type_error_with_invalid_factor_type(factor: object) -> None:
    money = Money(Decimal("100"), Currency.EUR)
    with pytest.raises(TypeError):
        money * factor


def test_money_is_hashable() -> None:
    money = Money(Decimal("100"), Currency.EUR)
    money_set = {money}
    assert money in money_set


@pytest.mark.parametrize(
    ("timestamp", "money", "recipient"),
    [
        ("not a datetime", Money(Decimal("100"), Currency.EUR), "Amazon"),
        (datetime.now(), "not a Money", "Amazon"),
        (datetime.now(), Money(Decimal("100"), Currency.EUR), 123),
    ],
)
def test_raises_type_error_with_invalid_arguments(
    timestamp: object, money: object, recipient: object
) -> None:
    with pytest.raises(TypeError):
        Transaction(timestamp, money, recipient)


@pytest.mark.parametrize(
    ("amount", "expected"),
    [
        (Decimal("1000"), True),
        (Decimal("1500"), True),
        (Decimal("999"), False),
    ],
)
def test_is_large_with_various_amounts(amount: Decimal, expected: bool) -> None:
    transaction = Transaction(datetime.now(), Money(amount, Currency.EUR), "Anna")
    assert transaction.is_large() is expected


def test_sorting_based_on_timestamp_orders_correctly() -> None:
    t1 = datetime(2026, 12, 7)
    t2 = datetime(2026, 12, 8)
    t3 = datetime(2026, 12, 9)

    transactions = [
        Transaction(t3, Money(Decimal("100"), Currency.EUR), "Anna"),
        Transaction(t2, Money(Decimal("100"), Currency.EUR), "Mike"),
        Transaction(t1, Money(Decimal("100"), Currency.EUR), "John"),
    ]
    ordered = sorted(transactions)

    assert ordered[0].timestamp == t1
    assert ordered[1].timestamp == t2
    assert ordered[2].timestamp == t3


def test_sorting_with_equal_timestamps_preserves_original_order() -> None:
    tied_timestamp = datetime(2026, 12, 8)

    transactions = [
        Transaction(tied_timestamp, Money(Decimal("100"), Currency.EUR), "Anna"),
        Transaction(tied_timestamp, Money(Decimal("100"), Currency.EUR), "Mike"),
    ]
    ordered = sorted(transactions)

    assert ordered[0].recipient == "Anna"
    assert ordered[1].recipient == "Mike"


def test_comparison_works_based_on_timestamp() -> None:
    t1 = datetime(2026, 10, 1)
    t2 = datetime(2026, 10, 2)

    transaction1 = Transaction(t1, Money(Decimal("100"), Currency.EUR), "Bob")
    transaction2 = Transaction(t2, Money(Decimal("100"), Currency.EUR), "Anna")

    assert transaction1 < transaction2


@pytest.mark.parametrize(
    ("threshold", "expected"),
    [(Decimal("1001"), False), (Decimal("100"), True), (Decimal("10000"), False)],
)
def test_is_large_works_correctly_with_different_thresholds(
    threshold: Decimal, expected: bool
) -> None:
    transaction = Transaction(datetime.now(), Money(Decimal("1000"), Currency.EUR), "Anna")
    assert transaction.is_large(threshold) == expected


def test_transaction_is_immutable() -> None:
    transaction = Transaction(datetime.now(), Money(Decimal("1000"), Currency.EUR), "Anna")

    with pytest.raises(FrozenInstanceError):
        transaction.recipient = "John"


def test_transaction_is_hashable() -> None:
    transaction = Transaction(datetime.now(), Money(Decimal("1000"), Currency.EUR), "Anna")
    transaction_set = {transaction}
    assert transaction in transaction_set
