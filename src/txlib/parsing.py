from collections.abc import Mapping
from datetime import datetime
from decimal import Decimal, InvalidOperation

from txlib.errors import ValidationError
from txlib.models import Currency, Money, Transaction

REQUIRED_FIELDS = ("Timestamp", "Amount", "Currency", "Recipient")


def parse_row(row: Mapping[str, str], row_number: int) -> Transaction:
    for field in REQUIRED_FIELDS:
        if field not in row:
            raise ValidationError(field=field, reason="key is missing", row_number=row_number)
        if row[field].strip() == "":
            raise ValidationError(field=field, reason="must not be empty", row_number=row_number)

    try:
        timestamp = datetime.strptime(row["Timestamp"], "%Y-%m-%d %H:%M:%S.%f")
    except ValueError as error:
        raise ValidationError(
            field="Timestamp", reason="invalid datetime format", row_number=row_number
        ) from error

    try:
        amount = Decimal(row["Amount"])
    except (ValueError, InvalidOperation) as error:
        raise ValidationError(
            field="Amount", reason="invalid amount format", row_number=row_number
        ) from error

    try:
        currency = Currency(row["Currency"])
    except ValueError as error:
        raise ValidationError(
            field="Currency",
            reason=f"accepted currencies: {[c.value for c in Currency]}",
            row_number=row_number,
        ) from error

    recipient = row["Recipient"].strip()

    try:
        money = Money(amount, currency)
    except ValueError as error:
        raise ValidationError(field="Amount", reason=str(error), row_number=row_number) from error

    return Transaction(timestamp, money, recipient)
