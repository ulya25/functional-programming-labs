from functools import cache


def count_ways(amount: int, coins: tuple[int, ...], idx: int = 0) -> int:
    if amount == 0:
        return 1
    if amount < 0 or idx == len(coins):
        return 0
    return count_ways(amount - coins[idx], coins, idx) + count_ways(
        amount, coins, idx + 1
    )


@cache
def count_ways_cached(amount: int, coins: tuple[int, ...], idx: int = 0) -> int:
    if amount == 0:
        return 1
    if amount < 0 or idx == len(coins):
        return 0
    return count_ways_cached(amount - coins[idx], coins, idx) + count_ways_cached(
        amount, coins, idx + 1
    )


def count_ways_iter(amount: int, coins: tuple[int, ...]) -> int:
    if amount < 0:
        return 0
    dp = [1] + [0] * amount
    for c in coins:
        for a in range(c, amount + 1):
            dp[a] += dp[a - c]
    return dp[amount]
