# Лабораторна робота №7. functools та operator

## Варіант 10: банківські транзакції

Записи: `id`, `type`, `amount`, `currency`, `status`. Конвеєр: завантажити дані (JSON/CSV), очистити, відібрати успішні, конвертувати суми в одну валюту, відсортувати та взяти Top-N; статистика рахується через `reduce`.

## Що де лежить

| Файл | Зміст |
|---|---|
| `core.py` | `pipeline` (через `reduce`), `normalize`, кроки конвеєра на `partial`, `aggregate`, `process_transactions` |
| `loaders.py` | `load_transactions` на `@singledispatch` |
| `models.py` | `Transaction` (TypedDict) та `TransactionRank` з `@total_ordering` |
| `main.py` | демонстрація на `sample_data.json` та `sample_data.csv` |
| `tests/test_lab07.py` | pytest-тести |

## Використані інструменти

- **`functools.reduce`**: `pipeline(value, *funcs)` та агрегація `count/total/average` (з початковим значенням, тому порожні дані безпечні);
- **`functools.partial`**: `partial(has_status, "success")`, `partial(convert, rates, target)` (курс валют), `partial(sorted, key=..., reverse=True)`, `partial(take, n)`, а також `mapf`/`filt`;
- **`operator`**: `itemgetter` (поля `id`, `amount`, `status`, ...) та `methodcaller` (`strip`, `lower`, `upper`);
- **`@singledispatch`**: `load_transactions` приймає JSON-рядок, CSV-рядок, шлях `str`, `Path`, відкритий текстовий файл і готовий `list[dict]`; для файлових джерел підтримано JSON і CSV (за розширенням `.csv`);
- **`@total_ordering`**: `TransactionRank` порівнюється за `amount`, потім за `id`; для чужих типів `__eq__` і `__lt__` повертають `NotImplemented`.

## Сортування

Багатокритеріальне сортування «сума за спаданням, потім `id` за зростанням» зроблено двома стабільними проходами: спочатку за `id`, потім за `amount` з `reverse=True`. Конвеєр не змінює вхідні дані: нормалізація та конвертація створюють нові словники.

## Структура

```
Lab_07/
  README.md
  requirements.txt
  pytest.ini
  core.py
  loaders.py
  models.py
  main.py
  sample_data.json
  sample_data.csv
  tests/test_lab07.py
```

## Запуск

```
pip install -r requirements.txt
python main.py
pytest
python -m mypy core.py loaders.py models.py main.py tests
python -m black .
python -m ruff check .
```