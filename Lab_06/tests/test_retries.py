import random

import pytest

from decorators import retries


def test_retries_success_on_third_attempt_without_real_sleep() -> None:
    calls = {"n": 0}
    sleeps: list[float] = []

    @retries(attempts=3, delay=0.1, backoff=2.0, sleep=sleeps.append)
    def flaky() -> str:
        calls["n"] += 1
        if calls["n"] < 3:
            raise RuntimeError("boom")
        return "ok"

    assert flaky() == "ok"
    assert calls["n"] == 3
    assert sleeps == pytest.approx([0.1, 0.2])


def test_retries_raises_last_exception_after_all_attempts() -> None:
    calls = {"n": 0}
    logs: list[str] = []

    @retries(attempts=3, sleep=lambda _: None, logger=logs.append)
    def always_fails() -> None:
        calls["n"] += 1
        raise TimeoutError("timeout")

    with pytest.raises(TimeoutError):
        always_fails()
    assert calls["n"] == 3
    assert any("fail after 3 attempts" in m for m in logs)


def test_retries_only_listed_exceptions() -> None:
    calls = {"n": 0}
    sleeps: list[float] = []

    @retries(attempts=3, exceptions=(ValueError,), sleep=sleeps.append)
    def raises_key_error() -> None:
        calls["n"] += 1
        raise KeyError("x")

    with pytest.raises(KeyError):
        raises_key_error()
    assert calls["n"] == 1
    assert sleeps == []


def test_retries_single_attempt_means_no_retry() -> None:
    calls = {"n": 0}

    @retries(attempts=1, sleep=lambda _: None)
    def fails() -> None:
        calls["n"] += 1
        raise RuntimeError

    with pytest.raises(RuntimeError):
        fails()
    assert calls["n"] == 1


@pytest.mark.parametrize("attempts", [0, -1])
def test_retries_invalid_attempts(attempts: int) -> None:
    with pytest.raises(ValueError):
        retries(attempts=attempts)


def test_retries_jitter_is_deterministic_with_patched_random(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(random, "random", lambda: 0.5)
    sleeps: list[float] = []
    calls = {"n": 0}

    @retries(attempts=3, delay=1.0, backoff=1.0, jitter=0.2, sleep=sleeps.append)
    def flaky() -> str:
        calls["n"] += 1
        if calls["n"] < 3:
            raise RuntimeError
        return "ok"

    assert flaky() == "ok"
    assert sleeps == pytest.approx([1.1, 1.1])


def test_retries_preserves_metadata() -> None:
    @retries(attempts=2)
    def documented() -> int:
        """Docstring."""
        return 1

    assert documented.__name__ == "documented"
    assert documented.__doc__ == "Docstring."
    assert hasattr(documented, "__wrapped__")
