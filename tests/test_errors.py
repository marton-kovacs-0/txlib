import pytest

from txlib.errors import SourceError, TxError, ValidationError


def test_tx_error_is_an_exception() -> None:
    assert issubclass(TxError, Exception)


def test_validation_error_is_a_tx_error() -> None:
    assert issubclass(ValidationError, TxError)


def test_source_error_is_a_tx_error() -> None:
    assert issubclass(SourceError, TxError)


def test_validation_error_stores_attributes() -> None:
    exc = ValidationError(field="Recipient", reason="must not be empty", row_number=4)
    assert exc.field == "Recipient"
    assert exc.reason == "must not be empty"
    assert exc.row_number == 4


def test_validation_error_message_includes_all_details() -> None:
    exc = ValidationError(field="Recipient", reason="must not be empty", row_number=4)
    assert str(exc) == "row 4: Recipient: must not be empty"


def test_validation_error_is_catchable_as_tx_error() -> None:
    with pytest.raises(TxError):
        raise ValidationError(field="Currency", reason="must not be empty", row_number=6)
