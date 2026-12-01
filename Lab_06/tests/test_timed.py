from collections.abc import Callable

import pytest

from decorators import timed


def make_clock(*ticks: float) -> Callable[[], float]:
    it = iter(ticks)
    return lambda: next(it)


def test_timed_uses_injected_clock_and_logger() -> None:
    logs: list[str] = []

    @timed("work", unit="ms", logger=logs.append, clock=make_clock(0.0, 0.012345))
    def work(x: int) -> int:
        return x * x

    assert work(5) == 25
    assert logs == ["[timed] work took 12.345 ms"]


def test_timed_units() -> None:
    logs: list[str] = []

    @timed(unit="s", logger=logs.append, clock=make_clock(0.0, 2.5))
    def slow() -> None:
        return None

    slow()
    assert logs == ["[timed] slow took 2.500 s"]


def test_timed_microseconds() -> None:
    logs: list[str] = []

    @timed("f", unit="us", logger=logs.append, clock=make_clock(0.0, 0.000123))
    def f() -> None:
        return None

    f()
    assert logs == ["[timed] f took 123.000 us"]


def test_timed_logs_even_when_function_raises() -> None:
    logs: list[str] = []

    @timed("boom", logger=logs.append, clock=make_clock(0.0, 0.001))
    def boom() -> None:
        raise ValueError("bad")

    with pytest.raises(ValueError):
        boom()
    assert len(logs) == 1
    assert "boom took" in logs[0]


def test_timed_default_label_is_function_name() -> None:
    logs: list[str] = []

    @timed(logger=logs.append, clock=make_clock(0.0, 0.0))
    def my_func() -> None:
        return None

    my_func()
    assert "my_func" in logs[0]


def test_timed_preserves_metadata() -> None:
    @timed(logger=lambda _: None)
    def documented(a: int) -> int:
        """Docstring."""
        return a

    assert documented.__name__ == "documented"
    assert documented.__doc__ == "Docstring."
    assert hasattr(documented, "__wrapped__")
