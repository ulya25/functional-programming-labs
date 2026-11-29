from collections.abc import Callable
from time import perf_counter

from algorithms import count_ways, count_ways_cached, count_ways_iter

SMALL = (1, 2, 5, 10, 20, 50)
BRITISH = (1, 2, 5, 10, 20, 50, 100, 200)


def measure(func: Callable[[], int]) -> tuple[int, float]:
    start = perf_counter()
    result = func()
    return result, perf_counter() - start


def compare(amount: int, coins: tuple[int, ...]) -> None:
    print(f"\namount={amount}, coins={coins}")
    naive, t_naive = measure(lambda: count_ways(amount, coins))
    count_ways_cached.cache_clear()
    cached, t_cached = measure(lambda: count_ways_cached(amount, coins))
    iterative, t_iter = measure(lambda: count_ways_iter(amount, coins))
    print(f"  recursion, no cache : {naive}  {t_naive:.6f} s")
    print(f"  recursion, lru_cache: {cached}  {t_cached:.6f} s")
    print(f"  iterative (dp)      : {iterative}  {t_iter:.6f} s")
    print(f"  cache_info: {count_ways_cached.cache_info()}")


def main() -> None:
    compare(100, SMALL)
    compare(200, BRITISH)


if __name__ == "__main__":
    main()
