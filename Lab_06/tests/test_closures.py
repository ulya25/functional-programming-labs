from closures import make_counter, make_id_generator


def test_counter_increments_from_start() -> None:
    c = make_counter(10)
    assert c() == 11
    assert c() == 12


def test_counter_default_start() -> None:
    c = make_counter()
    assert c() == 1


def test_counters_are_independent() -> None:
    a = make_counter()
    b = make_counter()
    a()
    a()
    assert b() == 1


def test_id_generator_sequence() -> None:
    gen = make_id_generator("txn")
    assert [gen(), gen(), gen()] == ["txn-1", "txn-2", "txn-3"]


def test_id_generator_custom_start() -> None:
    gen = make_id_generator("op", start=100)
    assert gen() == "op-100"
    assert gen() == "op-101"


def test_id_generators_keep_isolated_state() -> None:
    a = make_id_generator("a")
    b = make_id_generator("b")
    a()
    a()
    assert b() == "b-1"
