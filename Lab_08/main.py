from evaluator import UndefinedVariableError, execute
from model import AddVar, Print, SetVar, make_state, seq
from pretty import count_commands, describe_op, render, render_state

program = seq(
    SetVar("x", 5),
    SetVar("y", 10),
    AddVar("x", 3),
    seq(Print("x"), AddVar("y", -4), Print("y")),
)

print(render(program))
print()
print("commands:", count_commands(program))
print(describe_op(program))
print()

final = execute(program, make_state())
print(render_state(final))

try:
    execute(Print("missing"))
except UndefinedVariableError as err:
    print("error:", err)
