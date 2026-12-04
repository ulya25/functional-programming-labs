import pytest

from evaluator import ProgramError, UndefinedVariableError, execute
from model import (
    AddVar,
    Command,
    HasOp,
    Print,
    Sequence,
    SetVar,
    State,
    make_state,
    seq,
)
from pretty import count_commands, describe_op, render, render_state


def run(program: Command) -> State:
    return execute(program, make_state())


# --- окремі команди ---


def test_set_var() -> None:
    assert run(SetVar("x", 5)).env == {"x": 5}


def test_set_var_overwrites() -> None:
    assert run(seq(SetVar("x", 1), SetVar("x", 2))).env == {"x": 2}


def test_add_var() -> None:
    assert run(seq(SetVar("x", 5), AddVar("x", 3))).env["x"] == 8


def test_add_negative_delta() -> None:
    assert run(seq(SetVar("x", 5), AddVar("x", -10))).env["x"] == -5


def test_print_appends_output() -> None:
    state = run(seq(SetVar("x", 7), Print("x"), Print("x")))
    assert state.output == ("7", "7")


# --- помилки ---


def test_print_undefined_variable() -> None:
    with pytest.raises(UndefinedVariableError):
        run(Print("nope"))


def test_add_undefined_variable() -> None:
    with pytest.raises(UndefinedVariableError, match="nope"):
        run(AddVar("nope", 1))


def test_undefined_is_program_error() -> None:
    assert issubclass(UndefinedVariableError, ProgramError)
    assert issubclass(ProgramError, ValueError)


# --- послідовності та вкладеність ---


def test_empty_sequence_keeps_state() -> None:
    start = make_state({"a": 1})
    assert execute(seq(), start) == start


def test_sequence_order_matters() -> None:
    state = run(seq(SetVar("x", 2), AddVar("x", 3), Print("x")))
    assert state.output == ("5",)


def test_nested_sequences() -> None:
    program = seq(
        SetVar("x", 1),
        seq(AddVar("x", 1), seq(AddVar("x", 1), Print("x"))),
        Print("x"),
    )
    state = run(program)
    assert state.env["x"] == 3
    assert state.output == ("3", "3")


def test_deep_nesting() -> None:
    program: Command = SetVar("x", 0)
    for _ in range(50):
        program = seq(program, AddVar("x", 1))
    assert run(program).env["x"] == 50


# --- незмінність ---


def test_execute_does_not_mutate_input_state() -> None:
    start = make_state({"x": 1})
    execute(seq(AddVar("x", 5), Print("x")), start)
    assert start.env == {"x": 1}
    assert start.output == ()


def test_make_state_copies_dict() -> None:
    source = {"x": 1}
    state = make_state(source)
    source["x"] = 99
    assert state.env["x"] == 1


def test_state_env_is_read_only() -> None:
    state = make_state({"x": 1})
    with pytest.raises(TypeError):
        state.env["x"] = 2  # type: ignore[index]


def test_nodes_are_frozen() -> None:
    node = SetVar("x", 1)
    with pytest.raises(AttributeError):
        node.value = 2  # type: ignore[misc]


def test_nodes_are_hashable_and_comparable() -> None:
    assert SetVar("x", 1) == SetVar("x", 1)
    assert SetVar("x", 1) != SetVar("x", 2)
    assert len({Print("x"), Print("x")}) == 1
    assert hash(seq(Print("x"))) == hash(seq(Print("x")))


def test_program_reusable_with_different_states() -> None:
    program = seq(AddVar("x", 1), Print("x"))
    assert execute(program, make_state({"x": 1})).output == ("2",)
    assert execute(program, make_state({"x": 10})).output == ("11",)


# --- Literal / Protocol ---


def test_op_names() -> None:
    assert Print("x").op == "print"
    assert SetVar("x", 1).op == "set"
    assert AddVar("x", 1).op == "add"
    assert seq().op == "seq"


def test_protocol_describe_op() -> None:
    nodes: list[HasOp] = [Print("x"), SetVar("x", 1), AddVar("x", 1), seq()]
    assert [describe_op(n) for n in nodes] == [
        "operation: print",
        "operation: set",
        "operation: add",
        "operation: seq",
    ]


# --- pretty ---


def test_render_simple() -> None:
    assert render(SetVar("x", 5)) == "x = 5"
    assert render(AddVar("x", -2)) == "x += -2"
    assert render(Print("x")) == "print x"


def test_render_sequence_nested() -> None:
    program = seq(SetVar("x", 1), seq(Print("x")))
    assert render(program) == "seq {\n  x = 1\n  seq {\n    print x\n  }\n}"


def test_render_empty_sequence() -> None:
    assert render(Sequence(())) == "seq {}"


def test_count_commands() -> None:
    assert count_commands(seq()) == 0
    assert count_commands(Print("x")) == 1
    assert count_commands(seq(SetVar("x", 1), seq(Print("x"), Print("x")))) == 3


def test_render_state() -> None:
    state = run(seq(SetVar("b", 2), SetVar("a", 1), Print("a")))
    assert render_state(state) == "vars: a=1, b=2\noutput: 1"
    assert render_state(make_state()) == "vars: -\noutput: -"
