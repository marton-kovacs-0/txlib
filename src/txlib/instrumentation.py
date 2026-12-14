import functools
import logging
import time
from collections.abc import Callable
from types import TracebackType
from typing import Any

logger = logging.getLogger(__name__)


class Timer:
    """Context manager that times its block and exposes it as `.elapsed`."""

    def __init__(self, label: str) -> None:
        self.label = label

    def __enter__(self) -> "Timer":
        self.start = time.perf_counter()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.elapsed = time.perf_counter() - self.start
        logger.info("%s took %.3f s", self.label, self.elapsed)


def timed(func: Callable[..., Any]) -> Callable[..., Any]:
    """Decorator that logs how long each call to `func` took, at INFO level."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        try:
            result = func(*args, **kwargs)
        finally:
            elapsed = time.perf_counter() - start
            logger.info("%s took %.3f s", func.__name__, elapsed)
        return result

    return wrapper
