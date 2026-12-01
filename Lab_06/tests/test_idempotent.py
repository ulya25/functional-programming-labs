import pytest

from closures import make_id_generator
from decorators import idempotent, retries


def test_same_key_executes_once() -> None:
    calls = {"n": 0}

    def key_of(key: str, amount: int) -> str:
        return key

    @idempotent(key_of)
    def pay(key: str, amount: int) -> str:
        calls["n"] += 1
        return f"paid-{amount}"

    assert pay("k1", 10) == "paid-10"
    assert pay("k1", 10) == "paid-10"
    assert calls["n"] == 1


def test_different_keys_execute_separately() -> None:
    calls = {"n": 0}

    def key_of(key: str) -> str:
        return key

    @idempotent(key_of)
    def op(key: str) -> int:
        calls["n"] += 1
        return calls["n"]

    assert op("a") == 1
    assert op("b") == 2
    assert op("a") == 1
    assert calls["n"] == 2


def test_exception_is_not_stored_so_retry_runs_again() -> None:
    calls = {"n": 0}

    def key_of(key: str) -> str:
        return key

    @idempotent(key_of)
    def flaky(key: str) -> str:
        calls["n"] += 1
        if calls["n"] == 1:
            raise TimeoutError
        return "done"

    with pytest.raises(TimeoutError):
        flaky("k")
    assert flaky("k") == "done"
    assert flaky("k") == "done"
    assert calls["n"] == 2


def test_key_from_keyword_arguments() -> None:
    calls = {"n": 0}

    def key_of(key: str, amount: int) -> str:
        return key

    @idempotent(key_of)
    def pay(key: str, amount: int) -> int:
        calls["n"] += 1
        return amount

    assert pay(key="k", amount=5) == 5
    assert pay(key="k", amount=5) == 5
    assert calls["n"] == 1


def test_state_is_isolated_per_decorated_function() -> None:
    def key_of(key: str) -> str:
        return key

    @idempotent(key_of)
    def first(key: str) -> str:
        return "first"

    @idempotent(key_of)
    def second(key: str) -> str:
        return "second"

    assert first("k") == "first"
    assert second("k") == "second"


def test_idempotent_preserves_metadata() -> None:
    def key_of(x: int) -> int:
        return x

    @idempotent(key_of)
    def documented(x: int) -> int:
        """Docstring."""
        return x

    assert documented.__name__ == "documented"
    assert documented.__doc__ == "Docstring."
    assert hasattr(documented, "__wrapped__")


def test_retries_with_idempotent_does_not_duplicate_payment() -> None:
    ledger: list[tuple[str, int]] = []
    attempts = {"n": 0}
    new_id = make_id_generator("txn")

    def key_of(key: str, amount: int) -> str:
        return key

    @retries(attempts=3, exceptions=(TimeoutError,), sleep=lambda _: None)
    @idempotent(key_of)
    def send_payment(key: str, amount: int) -> str:
        attempts["n"] += 1
        if attempts["n"] < 3:
            raise TimeoutError("network")
        ledger.append((key, amount))
        return new_id()

    first = send_payment("pay-1", 100)
    again = send_payment("pay-1", 100)
    assert first == again == "txn-1"
    assert ledger == [("pay-1", 100)]
    assert attempts["n"] == 3
