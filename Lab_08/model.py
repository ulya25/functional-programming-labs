from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Literal, Protocol, TypeAlias

OpName: TypeAlias = Literal["print", "set", "add", "seq"]


@dataclass(frozen=True)
class Print:
    name: str
    op: OpName = field(default="print", init=False)


@dataclass(frozen=True)
class SetVar:
    name: str
    value: int
    op: OpName = field(default="set", init=False)


@dataclass(frozen=True)
class AddVar:
    name: str
    delta: int
    op: OpName = field(default="add", init=False)


@dataclass(frozen=True)
class Sequence:
    commands: tuple[Command, ...]
    op: OpName = field(default="seq", init=False)


Command: TypeAlias = Print | SetVar | AddVar | Sequence


class HasOp(Protocol):
    @property
    def op(self) -> OpName: ...


@dataclass(frozen=True)
class State:
    env: Mapping[str, int] = field(
        default_factory=lambda: MappingProxyType({}), hash=False
    )
    output: tuple[str, ...] = ()


def make_state(env: Mapping[str, int] | None = None) -> State:
    return State(env=MappingProxyType(dict(env or {})))


def seq(*commands: Command) -> Sequence:
    return Sequence(tuple(commands))
