# Лабораторна робота №8. Алгебраїчні типи даних «по-Python'івськи»

## Варіант 10: міні-мова команд

ADT: `Print`, `SetVar`, `AddVar`, `Sequence`. Інтерпретатор виконує програму над **незмінним** станом і повертає новий стан.

## Модель

| Вузол | Значення |
|---|---|
| `Print(name)` | додає значення змінної до виводу |
| `SetVar(name, value)` | присвоює змінній число |
| `AddVar(name, delta)` | додає число до існуючої змінної |
| `Sequence(commands)` | послідовність команд, може бути вкладеною |

- `Command = Print | SetVar | AddVar | Sequence` (`TypeAlias`, рекурсивний через `Sequence`);
- `OpName = Literal["print", "set", "add", "seq"]` - імена операцій (поле `op` кожного вузла);
- `HasOp` (`Protocol`) - структурний контракт «об'єкт має `op`», використовується в `describe_op`;
- `State(env, output)` - frozen dataclass; `env` це `MappingProxyType` (лише для читання), `output` - кортеж.

## Операції

- `execute(program, state)` - чистий інтерпретатор на `match/case`; вхідний стан не змінюється;
- `render(program)` - текстове представлення; `count_commands(program)` - статистика; `render_state(state)`;
- помилка `UndefinedVariableError` (підклас `ProgramError`/`ValueError`) для змінної, якої немає.

## Файли

```
Lab_08/
  model.py        # ADT, Literal, Protocol, State
  evaluator.py    # execute (match/case)
  pretty.py       # render, count_commands, describe_op
  main.py         # демо
  tests/test_lab08.py
  mypy.ini
  pytest.ini
  requirements.txt
  README.md
```

## Запуск

```
pip install -r requirements.txt
python main.py
pytest
python -m mypy --strict model.py evaluator.py pretty.py main.py tests
python -m black .
python -m ruff check .
```