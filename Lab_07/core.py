from collections.abc import Callable, Iterable, Mapping
from functools import partial, reduce
from itertools import islice
from operator import itemgetter, methodcaller
from typing import Any, TypeVar

from loaders import load_transactions
from models import Transaction

T = TypeVar("T")

get_id = itemgetter("id")
get_type = itemgetter("type")
get_amount = itemgetter("amount")
get_currency = itemgetter("currency")
get_status = itemgetter("status")

strip = methodcaller("strip")
lower = methodcaller("lower")
upper = methodcaller("upper")


def pipeline(value: Any, *funcs: Callable[[Any], Any]) -> Any:
    """Послідовно пропускає значення через функції (через reduce)."""
    return reduce(lambda acc, f: f(acc), funcs, value)


def normalize(record: Mapping[str, Any]) -> Transaction:
    return {
        "id": int(get_id(record)),
        "type": lower(strip(str(get_type(record)))),
        "amount": float(get_amount(record)),
        "currency": upper(strip(str(get_currency(record)))),
        "status": lower(strip(str(get_status(record)))),
    }


def mapf(fn: Callable[[Any], Any]) -> Callable[[Iterable[Any]], Any]:
    return partial(map, fn)


def filt(pred: Callable[[Any], bool]) -> Callable[[Iterable[Any]], Any]:
    return partial(filter, pred)


def has_status(status: str, t: Transaction) -> bool:
    return get_status(t) == status


def convert(rates: Mapping[str, float], target: str, t: Transaction) -> Transaction:
    """Конвертує суму в валюту `target` (курси задано відносно спільної бази)."""
    currency = get_currency(t)
    if currency not in rates or target not in rates:
        raise ValueError(f"Unknown currency: {currency!r} or {target!r}")
    amount = get_amount(t) * rates[currency] / rates[target]
    return {**t, "amount": round(amount, 2), "currency": target}


def take(n: int, items: Iterable[T]) -> list[T]:
    return list(islice(items, n))


def aggregate(transactions: Iterable[Transaction]) -> dict[str, float]:
    """count, total та average через reduce (початкове значення для порожніх)."""
    acc = reduce(
        lambda a, t: {"count": a["count"] + 1, "total": a["total"] + get_amount(t)},
        transactions,
        {"count": 0.0, "total": 0.0},
    )
    average = acc["total"] / acc["count"] if acc["count"] else 0.0
    return {"count": acc["count"], "total": acc["total"], "average": average}


def process_transactions(
    source: object,
    *,
    rates: Mapping[str, float],
    target: str = "UAH",
    top: int = 3,
) -> tuple[list[Transaction], dict[str, float]]:
    """Завантажити, очистити, відібрати успішні, конвертувати, ранжувати, Top-N."""
    successful: list[Transaction] = pipeline(
        load_transactions(source),
        mapf(normalize),
        filt(partial(has_status, "success")),
        mapf(partial(convert, rates, target)),
        list,
    )
    ranked: list[Transaction] = pipeline(
        successful,
        partial(sorted, key=get_id),
        partial(sorted, key=get_amount, reverse=True),
        partial(take, top),
    )
    return ranked, aggregate(successful)
