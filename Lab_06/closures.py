from collections.abc import Callable


def make_counter(start: int = 0) -> Callable[[], int]:
    value = start

    def inc() -> int:
        nonlocal value
        value += 1
        return value

    return inc


def make_id_generator(prefix: str, start: int = 1) -> Callable[[], str]:
    n = start - 1

    def next_id() -> str:
        nonlocal n
        n += 1
        return f"{prefix}-{n}"

    return next_id
