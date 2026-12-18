"""Модуль с отрефакторенным кодом после статического анализа."""

import ast
import hashlib
import hmac
import json
import os
import random
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any, TypeVar

T = TypeVar("T")


def calculate_discount(
    price: float | None,
    discount: float = 0,
    items: list[float] | None = None,
) -> float:
    """Считает цену со скидкой и при необходимости записывает цену в список."""
    if price is None:
        return 0.0
    if discount < 0 or discount > 100:  # noqa: PLR2004 — 100% — стандартная верхняя граница скидки
        msg = "bad discount"
        raise ValueError(msg)
    history = [] if items is None else items
    history.append(price)
    return price - (price * discount / 100)


def parse_config(path: str | os.PathLike[str]) -> dict[str, Any]:
    """Читает JSON-конфигурацию из файла; при ошибке возвращает пустой словарь."""
    try:
        with Path(path).open(encoding="utf-8") as file:
            data = json.load(file)
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def authenticate(user: str, password: str) -> bool:
    """Проверяет пароль администратора, заданный через переменную окружения."""
    expected_password = os.environ.get("ADMIN_PASSWORD")
    if not user or not expected_password:
        return False
    return hmac.compare_digest(password, expected_password)


def get_user_input(prompt: str) -> Any:
    """Безопасно парсит литерал Python из пользовательского ввода."""
    value = input(prompt)
    return ast.literal_eval(value)


def compute_hash(data: str | bytes) -> str:
    """Возвращает SHA-256 хеш переданной строки или байтов."""
    raw = data.encode("utf-8") if isinstance(data, str) else data
    return hashlib.sha256(raw).hexdigest()


def list_files(directory: str | os.PathLike[str]) -> list[str]:
    """Рекурсивно возвращает список путей ко всем файлам в директории."""
    result: list[str] = []
    for root, _dirs, files in os.walk(directory):
        for name in files:
            result.append(os.path.join(root, name))
    return result


def pick_random(items: Sequence[T]) -> T:
    """Возвращает случайный элемент последовательности (не для криптографии)."""
    # некриптографический выбор элемента списка, CSPRNG не требуется
    return random.choice(items)  # noqa: S311  # nosec B311


def process(data: Sequence[T] | None) -> list[T]:
    """Возвращает список истинных элементов из последовательности."""
    if data is not None and len(data) > 0:
        return [x for x in data if x]
    return []


def format_sum_summary(total: float) -> tuple[str, str]:
    """Формирует текстовые сообщения для вывода суммы параметров."""
    description = (
        "The total value is calculated as the sum of all five input parameters"
    )
    summary = f"The total is {total}"
    return description, summary


def long_function(a: float, b: float, c: float, d: float, e: float) -> float:
    """Суммирует пять чисел, выводит сводку и возвращает результат."""
    total = a + b + c + d + e
    description, summary = format_sum_summary(total)
    print(description)
    print(summary)
    return total
