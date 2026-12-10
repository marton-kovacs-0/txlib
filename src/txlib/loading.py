import csv
from dataclasses import dataclass
from pathlib import Path

from txlib.errors import SourceError, ValidationError
from txlib.parsing import REQUIRED_FIELDS, parse_row
from txlib.repository import Repository


@dataclass
class ImportResult:
    imported: int
    skipped: int
    errors: list[ValidationError]


def load_file(path: Path, repository: Repository) -> ImportResult:
    """Stream-parse a CSV file into the repository, collecting per-row errors.

    Raises `SourceError` if the file is missing or its header lacks a required
    column. A row that fails validation is skipped and its `ValidationError`
    is collected, rather than aborting the whole import.
    """
    imported = 0
    skipped = 0
    errors: list[ValidationError] = []

    try:
        with open(path, encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)

            if not all(field in (reader.fieldnames or []) for field in REQUIRED_FIELDS):
                raise SourceError(f"headers missing: {path}")

            for row_number, row in enumerate(reader, start=1):
                try:
                    transaction = parse_row(row, row_number)
                except ValidationError as error:
                    skipped += 1
                    errors.append(error)
                else:
                    repository.add(transaction)
                    imported += 1
    except FileNotFoundError as error:
        raise SourceError(f"file not found: {path}") from error

    return ImportResult(imported, skipped, errors)
