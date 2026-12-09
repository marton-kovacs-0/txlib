from datetime import datetime
from decimal import Decimal, InvalidOperation

import pytest

from txlib.errors import ValidationError
from txlib.models import Currency
from txlib.parsing import parse_row

VALID_ROW = {
    "Timestamp": "2024-04-27 13:59:08.985760",
    "Amount": "815.85",
    "Currency": "GBP",
    "Recipient": "Amazon",
}


@pytest.mark.parametrize(
    "row, expected_field, expected_reason",
    [
        ({k: v for k, v in VALID_ROW.items() if k != "Timestamp"}, "Timestamp", "key is missing"),
        ({k: v for k, v in VALID_ROW.items() if k != "Amount"}, "Amount", "key is missing"),
        ({k: v for k, v in VALID_ROW.items() if k != "Currency"}, "Currency", "key is missing"),
        ({k: v for k, v in VALID_ROW.items() if k != "Recipient"}, "Recipient", "key is missing"),
        (VALID_ROW | {"Timestamp": ""}, "Timestamp", "must not be empty"),
        (VALID_ROW | {"Amount": "   "}, "Amount", "must not be empty"),
        (VALID_ROW | {"Currency": ""}, "Currency", "must not be empty"),
        (VALID_ROW | {"Recipient": ""}, "Recipient", "must not be empty"),
    ],
)
def test_parse_row_raises_on_missing_or_empty_field(row, expected_field, expected_reason) -> None:
    with pytest.raises(ValidationError, match=expected_reason) as exception_info:
        parse_row(row=row, row_number=1)

    assert exception_info.value.field == expected_field
    assert expected_reason in str(exception_info.value)


@pytest.mark.parametrize(
    "row, expected_field, expected_reason, expected_cause_type",
    [
        (
            VALID_ROW | {"Timestamp": "2024/04/27"},
            "Timestamp",
            "invalid datetime format",
            ValueError,
        ),
        (
            VALID_ROW | {"Amount": "not-a-number"},
            "Amount",
            "invalid amount format",
            InvalidOperation,
        ),
        (VALID_ROW | {"Currency": "XYZ"}, "Currency", "accepted currencies", ValueError),
        (VALID_ROW | {"Amount": "-5.00"}, "Amount", "amount must not be negative", ValueError),
        (VALID_ROW | {"Amount": "NaN"}, "Amount", "amount cannot be NaN", ValueError),
        (VALID_ROW | {"Amount": "Infinity"}, "Amount", "amount cannot be infinite", ValueError),
    ],
)
def test_parse_row_raises_with_correct_cause(
    row, expected_field, expected_reason, expected_cause_type
) -> None:
    with pytest.raises(ValidationError) as exception_info:
        parse_row(row, row_number=1)

    assert exception_info.value.field == expected_field
    assert expected_reason in str(exception_info.value)
    assert isinstance(exception_info.value.__cause__, expected_cause_type)


@pytest.mark.parametrize("row_number", [1, 7, 134])
def test_parse_row_includes_row_number_in_error(row_number) -> None:
    row = {k: v for k, v in VALID_ROW.items() if k != "Amount"}
    with pytest.raises(ValidationError) as exception_info:
        parse_row(row, row_number=row_number)

    assert exception_info.value.row_number == row_number
    assert f"row {row_number}" in str(exception_info.value)


def test_successful_parsing_with_valid_row() -> None:
    transaction = parse_row(row=VALID_ROW, row_number=1)
    assert transaction.timestamp == datetime(2024, 4, 27, 13, 59, 8, 985760)
    assert transaction.money.amount == Decimal("815.85")
    assert transaction.money.currency == Currency.GBP
    assert transaction.recipient == "Amazon"


def test_successful_parsing_with_white_space_in_recipient() -> None:
    row = VALID_ROW | {"Recipient": "  Amazon"}
    transaction = parse_row(row=row, row_number=1)
    assert transaction.recipient == "Amazon"
