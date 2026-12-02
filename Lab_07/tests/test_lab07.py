import io
import json
from copy import deepcopy
from functools import partial, reduce
from operator import itemgetter, lt, methodcaller, mul
from pathlib import Path
from typing import Any

import pytest

from core import (
    aggregate,
    convert,
    filt,
    has_status,
    mapf,
    normalize,
    pipeline,
    process_transactions,
    take,
)
from loaders import load_transactions
from models import Transaction, TransactionRank

BASE = Path(__file__).resolve().parent.parent
RATES = {"UAH": 1.0, "USD": 40.0, "EUR": 43.0}


@pytest.fixture
def raw() -> list[dict[str, Any]]:
    return [
        {
            "id": 1,
            "type": " Deposit ",
            "amount": 1000.0,
            "currency": "uah",
            "status": "Success",
        },
        {
            "id": 2,
            "type": "withdrawal",
            "amount": 25.0,
            "currency": "USD",
            "status": "success",
        },
        {
            "id": 3,
            "type": "transfer",
            "amount": 100.0,
            "currency": "EUR",
            "status": "failed",
        },
        {
            "id": 4,
            "type": "deposit",
            "amount": 500.0,
            "currency": "USD",
            "status": "success",
        },
        {
            "id": 5,
            "type": "transfer",
            "amount": 10.0,
            "currency": "EUR",
            "status": "pending",
        },
        {
            "id": 6,
            "type": "withdrawal",
            "amount": 2000.0,
            "currency": "UAH",
            "status": "success",
        },
        {
            "id": 7,
            "type": "deposit",
            "amount": 50.0,
            "currency": "EUR",
            "status": "success",
        },
    ]


def test_pipeline_applies_functions_in_order() -> None:
    inc = lambda x: x + 1
    dbl = lambda x: x * 2
    assert pipeline(3, inc, dbl, inc) == 9


def test_pipeline_without_functions_returns_value() -> None:
    assert pipeline(42) == 42


def test_reduce_with_initial_value_on_empty() -> None:
    assert reduce(mul, [], 1) == 1


def test_itemgetter_multi_key_sorting() -> None:
    rows = [{"a": 1, "b": 2}, {"a": 1, "b": 1}, {"a": 0, "b": 9}]
    assert sorted(rows, key=itemgetter("a", "b")) == [
        {"a": 0, "b": 9},
        {"a": 1, "b": 1},
        {"a": 1, "b": 2},
    ]


def test_methodcaller() -> None:
    assert methodcaller("strip")("  x ") == "x"
    assert methodcaller("upper")("usd") == "USD"


def test_normalize_cleans_and_converts_types() -> None:
    row = {
        "id": "7",
        "type": " Deposit ",
        "amount": "12.5",
        "currency": " eur ",
        "status": " SUCCESS ",
    }
    assert normalize(row) == {
        "id": 7,
        "type": "deposit",
        "amount": 12.5,
        "currency": "EUR",
        "status": "success",
    }


def test_normalize_does_not_mutate_input() -> None:
    row = {
        "id": "7",
        "type": " Deposit ",
        "amount": "12.5",
        "currency": "eur",
        "status": "ok",
    }
    original = deepcopy(row)
    normalize(row)
    assert row == original


def test_partial_has_status() -> None:
    is_success = partial(has_status, "success")
    t: Transaction = {
        "id": 1,
        "type": "x",
        "amount": 1.0,
        "currency": "UAH",
        "status": "success",
    }
    assert is_success(t) is True
    assert is_success({**t, "status": "failed"}) is False


def test_partial_convert_rates() -> None:
    to_uah = partial(convert, RATES, "UAH")
    t: Transaction = {
        "id": 1,
        "type": "x",
        "amount": 10.0,
        "currency": "USD",
        "status": "success",
    }
    assert to_uah(t) == {**t, "amount": 400.0, "currency": "UAH"}


def test_convert_unknown_currency() -> None:
    t: Transaction = {
        "id": 1,
        "type": "x",
        "amount": 10.0,
        "currency": "XXX",
        "status": "success",
    }
    with pytest.raises(ValueError):
        convert(RATES, "UAH", t)


def test_mapf_and_filt_are_lazy_partials() -> None:
    assert list(mapf(lambda x: x * 2)([1, 2, 3])) == [2, 4, 6]
    assert list(filt(lambda x: x > 1)([1, 2, 3])) == [2, 3]


def test_take() -> None:
    assert take(2, [1, 2, 3]) == [1, 2]
    assert take(0, [1, 2, 3]) == []


def test_aggregate_values() -> None:
    ts: list[Transaction] = [
        {"id": 1, "type": "x", "amount": 10.0, "currency": "UAH", "status": "success"},
        {"id": 2, "type": "x", "amount": 30.0, "currency": "UAH", "status": "success"},
    ]
    assert aggregate(ts) == {"count": 2.0, "total": 40.0, "average": 20.0}


def test_aggregate_empty() -> None:
    assert aggregate([]) == {"count": 0.0, "total": 0.0, "average": 0.0}


def test_process_transactions_top_and_stats(raw: list[dict[str, Any]]) -> None:
    top, stats = process_transactions(raw, rates=RATES, target="UAH", top=3)
    assert [t["id"] for t in top] == [4, 7, 6]
    assert [t["amount"] for t in top] == pytest.approx([20000.0, 2150.0, 2000.0])
    assert stats == pytest.approx({"count": 5.0, "total": 26150.0, "average": 5230.0})


def test_process_transactions_tie_break_by_id(raw: list[dict[str, Any]]) -> None:
    top, _ = process_transactions(raw, rates=RATES, target="UAH", top=5)
    assert [t["id"] for t in top] == [4, 7, 6, 1, 2]


def test_process_transactions_filters_non_success(raw: list[dict[str, Any]]) -> None:
    top, _ = process_transactions(raw, rates=RATES, top=10)
    assert {t["id"] for t in top}.isdisjoint({3, 5})


def test_process_transactions_does_not_mutate_input(raw: list[dict[str, Any]]) -> None:
    original = deepcopy(raw)
    process_transactions(raw, rates=RATES, top=3)
    assert raw == original


def test_process_transactions_top_zero_and_empty_source() -> None:
    assert process_transactions([], rates=RATES, top=3) == (
        [],
        {"count": 0.0, "total": 0.0, "average": 0.0},
    )
    top, _ = process_transactions(BASE / "sample_data.json", rates=RATES, top=0)
    assert top == []


def _normalized(records: list[dict[str, Any]]) -> list[Transaction]:
    return [normalize(r) for r in records]


def test_loader_json_string_path_and_file_give_same_result(
    raw: list[dict[str, Any]], tmp_path: Path
) -> None:
    text = json.dumps(raw)
    p = tmp_path / "data.json"
    p.write_text(text, encoding="utf-8")

    from_str = load_transactions(text)
    from_path_str = load_transactions(str(p))
    from_path = load_transactions(p)
    with open(p, encoding="utf-8") as f:
        from_file = load_transactions(f)
    from_list = load_transactions(raw)

    assert from_str == from_path_str == from_path == from_file == from_list == raw


def test_loader_csv_matches_json_after_normalize() -> None:
    from_json = load_transactions(BASE / "sample_data.json")
    from_csv_path = load_transactions(BASE / "sample_data.csv")
    from_csv_str_path = load_transactions(str(BASE / "sample_data.csv"))
    csv_text = (BASE / "sample_data.csv").read_text(encoding="utf-8")
    from_csv_text = load_transactions(csv_text)
    with open(BASE / "sample_data.csv", encoding="utf-8") as f:
        from_csv_file = load_transactions(f)

    expected = _normalized(from_json)
    for other in (from_csv_path, from_csv_str_path, from_csv_text, from_csv_file):
        assert _normalized(other) == expected


def test_loader_stringio_json_and_csv() -> None:
    assert load_transactions(io.StringIO('[{"id": 1}]')) == [{"id": 1}]
    assert load_transactions(io.StringIO("id,type\n1,deposit\n")) == [
        {"id": "1", "type": "deposit"}
    ]


def test_loader_list_returns_copy(raw: list[dict[str, Any]]) -> None:
    loaded = load_transactions(raw)
    loaded[0]["id"] = 999
    assert raw[0]["id"] == 1


def test_loader_list_validation() -> None:
    with pytest.raises(ValueError):
        load_transactions([1, 2, 3])


def test_loader_unsupported_type() -> None:
    with pytest.raises(TypeError):
        load_transactions(123)


def test_loader_missing_file_and_bad_json(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load_transactions(tmp_path / "nope.json")
    with pytest.raises(json.JSONDecodeError):
        load_transactions("[not json")


def test_loader_empty_inputs() -> None:
    assert load_transactions([]) == []
    assert load_transactions("[]") == []


def test_transaction_rank_all_comparisons() -> None:
    a = TransactionRank(1, 10.0)
    b = TransactionRank(2, 10.0)
    c = TransactionRank(1, 20.0)
    same = TransactionRank(1, 10.0)

    assert a == same
    assert (a != same) is False
    assert a != b
    assert a < b and a <= b
    assert b > a and b >= a
    assert a <= same and a >= same
    assert not (a < same) and not (a > same)
    assert b < c and c > b and c >= b


def test_transaction_rank_sorting_and_max() -> None:
    ranks = [TransactionRank(3, 5.0), TransactionRank(1, 9.0), TransactionRank(2, 5.0)]
    assert sorted(ranks) == [
        TransactionRank(2, 5.0),
        TransactionRank(3, 5.0),
        TransactionRank(1, 9.0),
    ]
    assert max(ranks) == TransactionRank(1, 9.0)


def test_transaction_rank_foreign_types_return_not_implemented() -> None:
    rank = TransactionRank(1, 10.0)
    assert rank.__eq__(5) is NotImplemented
    assert rank.__lt__(5) is NotImplemented
    assert (rank == 5) is False
    with pytest.raises(TypeError):
        lt(rank, 5)


def test_transaction_rank_is_hashable() -> None:
    assert len({TransactionRank(1, 10.0), TransactionRank(1, 10.0)}) == 1


def test_transaction_rank_from_transaction() -> None:
    t: Transaction = {
        "id": 4,
        "type": "x",
        "amount": 5.0,
        "currency": "UAH",
        "status": "success",
    }
    assert TransactionRank.from_transaction(t) == TransactionRank(4, 5.0)
