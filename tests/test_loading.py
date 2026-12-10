from pathlib import Path

import pytest

from txlib.errors import SourceError, ValidationError
from txlib.loading import load_file
from txlib.repository import InMemoryRepository

VALID_CSV = (
    "Timestamp,Amount,Currency,Recipient\n"
    "2024-04-27 13:59:08.985760,815.85,GBP,Amazon\n"
    "2024-01-13 13:59:08.985760,373.09,JPY,Starbucks\n"
)


def write_csv(path: Path, content: str) -> Path:
    path.write_text(content, encoding="utf-8")
    return path


def test_load_file_raises_source_error_for_missing_file(tmp_path: Path) -> None:
    missing = tmp_path / "does_not_exist.csv"

    with pytest.raises(SourceError) as exception_info:
        load_file(missing, InMemoryRepository())

    assert isinstance(exception_info.value.__cause__, FileNotFoundError)


def test_load_file_raises_source_error_for_missing_required_column(tmp_path: Path) -> None:
    path = write_csv(
        tmp_path / "bad_header.csv",
        "Timestamp,Amount,Recipient\n2024-01-01 00:00:00.000000,10.00,Amazon\n",
    )

    with pytest.raises(SourceError):
        load_file(path, InMemoryRepository())


def test_load_file_raises_source_error_for_empty_file(tmp_path: Path) -> None:
    path = write_csv(tmp_path / "empty.csv", "")

    with pytest.raises(SourceError):
        load_file(path, InMemoryRepository())


def test_load_file_imports_all_valid_rows(tmp_path: Path) -> None:
    path = write_csv(tmp_path / "valid.csv", VALID_CSV)
    repository = InMemoryRepository()

    result = load_file(path, repository)

    assert result.imported == 2
    assert result.skipped == 0
    assert result.errors == []
    assert len(repository.all()) == 2


def test_load_file_skips_invalid_rows_and_continues(tmp_path: Path) -> None:
    content = (
        "Timestamp,Amount,Currency,Recipient\n"
        "2024-04-27 13:59:08.985760,815.85,GBP,Amazon\n"
        "2024-01-13 13:59:08.985760,not-a-number,JPY,Starbucks\n"
        "2024-02-01 13:59:08.985760,20.00,USD,\n"
        "2024-03-01 13:59:08.985760,30.00,USD,Netflix\n"
    )
    path = write_csv(tmp_path / "mixed.csv", content)
    repository = InMemoryRepository()

    result = load_file(path, repository)

    assert result.imported == 2
    assert result.skipped == 2
    assert len(result.errors) == 2
    assert all(isinstance(error, ValidationError) for error in result.errors)
    assert len(repository.all()) == 2


def test_load_file_records_correct_row_number_and_field_for_each_error(tmp_path: Path) -> None:
    content = (
        "Timestamp,Amount,Currency,Recipient\n"
        "2024-04-27 13:59:08.985760,815.85,GBP,Amazon\n"
        "2024-01-13 13:59:08.985760,not-a-number,JPY,Starbucks\n"
        "2024-02-01 13:59:08.985760,20.00,USD,\n"
    )
    path = write_csv(tmp_path / "mixed.csv", content)

    result = load_file(path, InMemoryRepository())

    assert result.errors[0].row_number == 2
    assert result.errors[0].field == "Amount"
    assert result.errors[1].row_number == 3
    assert result.errors[1].field == "Recipient"
