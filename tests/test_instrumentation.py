import logging
import time

import pytest

from txlib.instrumentation import Timer, timed


def test_timer_records_elapsed_time() -> None:
    with Timer("test") as timer:
        time.sleep(0.01)

    assert timer.elapsed >= 0.01


def test_timer_logs_at_info_level(caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.INFO), Timer("my-block"):
        pass

    assert any("my-block" in record.getMessage() for record in caplog.records)


def test_timer_does_not_suppress_exceptions() -> None:
    with pytest.raises(ValueError), Timer("boom"):
        raise ValueError("boom")


def test_timer_sets_elapsed_even_when_exception_is_raised() -> None:
    timer = Timer("boom")
    with pytest.raises(ValueError), timer:
        raise ValueError("boom")

    assert timer.elapsed >= 0


def test_timed_preserves_name_and_docstring() -> None:
    @timed
    def add(a: int, b: int) -> int:
        """Adds two numbers."""
        return a + b

    assert add.__name__ == "add"
    assert add.__doc__ == "Adds two numbers."


def test_timed_returns_the_wrapped_functions_result() -> None:
    @timed
    def add(a: int, b: int) -> int:
        return a + b

    assert add(2, 3) == 5


def test_timed_passes_through_args_and_kwargs() -> None:
    @timed
    def greet(name: str, greeting: str = "Hello") -> str:
        return f"{greeting}, {name}!"

    assert greet("Marci", greeting="Szia") == "Szia, Marci!"


def test_timed_logs_at_info_level(caplog: pytest.LogCaptureFixture) -> None:
    @timed
    def add(a: int, b: int) -> int:
        return a + b

    with caplog.at_level(logging.INFO):
        add(2, 3)

    assert any("add" in record.getMessage() for record in caplog.records)


def test_timed_propagates_exceptions_and_still_logs(caplog: pytest.LogCaptureFixture) -> None:
    @timed
    def boom() -> None:
        raise ValueError("boom")

    with caplog.at_level(logging.INFO), pytest.raises(ValueError):
        boom()

    assert any("boom" in record.getMessage() for record in caplog.records)
