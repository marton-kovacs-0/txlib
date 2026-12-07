from dataclasses import FrozenInstanceError
from decimal import Decimal

import pytest

from txlib.models import Currency, Money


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
