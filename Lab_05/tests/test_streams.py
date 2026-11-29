from collections.abc import Iterator
from itertools import count

import pytest

from streams import (
    chunked,
    drop,
    naturals,
    running_batch_totals,
    select_batches,
    sliding_window,
    take,
)


def counting_source(log: list[int]) -> Iterator[int]:
    n = 0
    while True:
        n += 1
        log.append(n)
        yield n


def test_chunked_basic() -> None:
    assert list(chunked([1, 2, 3, 4, 5], 2)) == [(1, 2), (3, 4), (5,)]


def test_chunked_exact_multiple() -> None:
    assert list(chunked([1, 2, 3, 4], 2)) == [(1, 2), (3, 4)]


def test_chunked_empty_source() -> None:
    assert list(chunked([], 3)) == []


def test_chunked_k_larger_than_length() -> None:
    assert list(chunked([1, 2], 5)) == [(1, 2)]


@pytest.mark.parametrize("k", [0, -1, -10])
def test_chunked_invalid_k(k: int) -> None:
    with pytest.raises(ValueError):
        list(chunked([1, 2, 3], k))


def test_chunked_infinite_source() -> None:
    assert take(3, chunked(count(1), 4)) == [
        (1, 2, 3, 4),
        (5, 6, 7, 8),
        (9, 10, 11, 12),
    ]


def test_chunked_is_lazy() -> None:
    log: list[int] = []
    result = take(2, chunked(counting_source(log), 3))
    assert result == [(1, 2, 3), (4, 5, 6)]
    assert len(log) == 6


def test_chunked_does_not_compute_before_request() -> None:
    log: list[int] = []
    chunked(counting_source(log), 3)
    assert log == []


def test_take_zero_and_empty() -> None:
    assert take(0, count(1)) == []
    assert take(5, []) == []


def test_take_continues_same_iterator() -> None:
    xs = iter(count(1))
    assert take(5, xs) == [1, 2, 3, 4, 5]
    assert take(3, xs) == [6, 7, 8]


def test_drop_then_take() -> None:
    assert take(3, drop(10, count(0))) == [10, 11, 12]


def test_drop_zero_and_more_than_length() -> None:
    assert list(drop(0, [1, 2, 3])) == [1, 2, 3]
    assert list(drop(10, [1, 2, 3])) == []


def test_naturals() -> None:
    assert take(5, naturals()) == [1, 2, 3, 4, 5]
    assert take(3, naturals(10)) == [10, 11, 12]


def test_sliding_window_basic() -> None:
    assert list(sliding_window([1, 2, 3, 4], 3)) == [(1, 2, 3), (2, 3, 4)]


def test_sliding_window_k_larger_than_length() -> None:
    assert list(sliding_window([1, 2], 3)) == []


def test_sliding_window_invalid_k() -> None:
    with pytest.raises(ValueError):
        list(sliding_window([1, 2, 3], 0))


def test_sliding_window_on_infinite_stream() -> None:
    assert take(3, sliding_window(naturals(), 2)) == [(1, 2), (2, 3), (3, 4)]


def test_select_batches_skip_and_take() -> None:
    assert select_batches(count(1), k=3, skip=1, n=2) == [(4, 5, 6), (7, 8, 9)]


def test_select_batches_n_zero() -> None:
    assert select_batches(count(1), k=3, skip=2, n=0) == []


def test_select_batches_skip_everything() -> None:
    assert select_batches([1, 2, 3], k=2, skip=10, n=2) == []


def test_select_batches_is_lazy() -> None:
    log: list[int] = []
    select_batches(counting_source(log), k=3, skip=1, n=2)
    assert len(log) == 9


def test_running_batch_totals() -> None:
    assert list(running_batch_totals([(1, 2, 3), (4, 5, 6)])) == [6, 21]
    assert list(running_batch_totals([])) == []
