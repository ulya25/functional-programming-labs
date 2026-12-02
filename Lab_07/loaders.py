import csv
import io
import json
from functools import singledispatch
from pathlib import Path
from typing import Any

Records = list[dict[str, Any]]


def _check_records(data: Any) -> Records:
    if not isinstance(data, list) or not all(isinstance(x, dict) for x in data):
        raise ValueError("Expected list of dicts")
    return [dict(x) for x in data]


def _from_json_text(text: str) -> Records:
    return _check_records(json.loads(text))


def _from_csv_text(text: str) -> Records:
    return [dict(row) for row in csv.DictReader(io.StringIO(text))]


def _from_path(path: Path) -> Records:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".csv":
        return _from_csv_text(text)
    return _from_json_text(text)


@singledispatch
def load_transactions(src: object) -> Records:
    """Єдина точка входу: JSON/CSV рядок, шлях, відкритий файл або список."""
    raise TypeError(f"Unsupported type: {type(src)!r}")


@load_transactions.register
def _(src: str) -> Records:
    s = src.strip()
    if s.startswith("["):
        return _from_json_text(s)
    if "\n" in s:
        return _from_csv_text(s)
    return _from_path(Path(s))


@load_transactions.register
def _(src: Path) -> Records:
    return _from_path(src)


@load_transactions.register
def _(src: io.TextIOBase) -> Records:
    text = src.read()
    name = str(getattr(src, "name", ""))
    if name.lower().endswith(".csv") or not text.lstrip().startswith("["):
        return _from_csv_text(text)
    return _from_json_text(text)


@load_transactions.register
def _(src: list) -> Records:
    return _check_records(src)
