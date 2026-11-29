import pytest

from algorithms import count_ways, count_ways_cached, count_ways_iter

SMALL = (1, 2, 5, 10, 20, 50)
BRITISH = (1, 2, 5, 10, 20, 50, 100, 200)

CASES = [
    (0, (1, 2), 1),
    (3, (2,), 0),
    (5, (1, 2, 5), 4),
    (7, (), 0),
    (0, (), 1),
    (-1, (1, 2), 0),
    (100, SMALL, 4562),
]


@pytest.mark.parametrize("amount, coins, expected", CASES)
def test_all_versions_give_expected(
    amount: int, coins: tuple[int, ...], expected: int
) -> None:
    assert count_ways(amount, coins) == expected
    assert count_ways_cached(amount, coins) == expected
    assert count_ways_iter(amount, coins) == expected


def test_large_case_cached_and_iter() -> None:
    assert count_ways_cached(200, BRITISH) == 73682
    assert count_ways_iter(200, BRITISH) == 73682


def test_cache_info_and_clear() -> None:
    count_ways_cached.cache_clear()
    assert count_ways_cached.cache_info().currsize == 0
    count_ways_cached(100, SMALL)
    info = count_ways_cached.cache_info()
    assert info.hits > 0
    assert info.currsize > 0
    count_ways_cached.cache_clear()
    assert count_ways_cached.cache_info().currsize == 0


def test_order_of_coins_does_not_change_result() -> None:
    assert count_ways(30, (1, 5, 10)) == count_ways(30, (10, 5, 1))


def test_recursion_limit_vs_iteration() -> None:
    with pytest.raises(RecursionError):
        count_ways(5000, (1,))
    assert count_ways_iter(5000, (1,)) == 1
    assert count_ways_iter(10000, (1, 2, 5)) == 5004001
