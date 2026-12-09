class TxError(Exception):
    """Base class for every error raised by txlib."""


class SourceError(TxError):
    """The input file could not be read, or is missing required columns."""


class ValidationError(TxError):
    """One field of one row failed validation."""

    def __init__(self, field: str, reason: str, row_number: int) -> None:
        super().__init__(f"row {row_number}: {field}: {reason}")
        self.field = field
        self.reason = reason
        self.row_number = row_number
