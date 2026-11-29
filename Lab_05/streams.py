from collections import deque
from collections.abc import Iterable, Iterator
from itertools import accumulate, count, islice
from typing import TypeVar

T = TypeVar("T")


def chunked(it: Iterable[T], k: int) -> Iterator[tuple[T, ...]]:
    if k <= 0:
        raise ValueError("Error: k must be positive")
    iterator = iter(it)
    while batch := tuple(islice(iterator, k)):
        yield batch


def take(n: int, it: Iterable[T]) -> list[T]:
    return list(islice(it, n))


def drop(n: int, it: Iterable[T]) -> Iterator[T]:
    it = iter(it)
    next(islice(it, n, n), None)
    return it


def naturals(start: int = 1) -> Iterator[int]:
    yield from count(start)


def sliding_window(it: Iterable[T], k: int) -> Iterator[tuple[T, ...]]:
    if k <= 0:
        raise ValueError("Error: k must be positive")
    it = iter(it)
    dq: deque[T] = deque(maxlen=k)
    for _ in range(k):
        try:
            dq.append(next(it))
        except StopIteration:
            return
    yield tuple(dq)
    for x in it:
        dq.append(x)
        yield tuple(dq)


def select_batches(it: Iterable[T], k: int, skip: int, n: int) -> list[tuple[T, ...]]:
    return take(n, drop(skip, chunked(it, k)))


def running_batch_totals(batches: Iterable[tuple[int, ...]]) -> Iterator[int]:
    return accumulate(sum(b) for b in batches)
