from __future__ import annotations

from types import MappingProxyType

from model import AddVar, Command, Print, Sequence, SetVar, State, make_state


class ProgramError(ValueError):
    """Базова помилка виконання програми."""


class UndefinedVariableError(ProgramError):
    """Звернення до змінної, якої немає у стані."""


def _lookup(state: State, name: str) -> int:
    try:
        return state.env[name]
    except KeyError:
        raise UndefinedVariableError(f"undefined variable: {name}") from None


def execute(program: Command, state: State | None = None) -> State:
    current = state if state is not None else make_state()
    match program:
        case Print(name=name):
            return State(current.env, (*current.output, str(_lookup(current, name))))
        case SetVar(name=name, value=value):
            return State(MappingProxyType({**current.env, name: value}), current.output)
        case AddVar(name=name, delta=delta):
            new_value = _lookup(current, name) + delta
            new_env = MappingProxyType({**current.env, name: new_value})
            return State(new_env, current.output)
        case Sequence(commands=commands):
            for command in commands:
                current = execute(command, current)
            return current
