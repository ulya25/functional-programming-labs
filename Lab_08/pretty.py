from __future__ import annotations

from model import AddVar, Command, HasOp, Print, Sequence, SetVar, State


def render(program: Command, indent: int = 0) -> str:
    pad = "  " * indent
    match program:
        case Print(name=name):
            return f"{pad}print {name}"
        case SetVar(name=name, value=value):
            return f"{pad}{name} = {value}"
        case AddVar(name=name, delta=delta):
            return f"{pad}{name} += {delta}"
        case Sequence(commands=commands):
            if not commands:
                return f"{pad}seq {{}}"
            body = "\n".join(render(c, indent + 1) for c in commands)
            return f"{pad}seq {{\n{body}\n{pad}}}"


def count_commands(program: Command) -> int:
    match program:
        case Print() | SetVar() | AddVar():
            return 1
        case Sequence(commands=commands):
            return sum(count_commands(c) for c in commands)


def describe_op(node: HasOp) -> str:
    return f"operation: {node.op}"


def render_state(state: State) -> str:
    variables = ", ".join(f"{k}={v}" for k, v in sorted(state.env.items())) or "-"
    output = " | ".join(state.output) or "-"
    return f"vars: {variables}\noutput: {output}"
