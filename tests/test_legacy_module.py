"""Тесты для проверки корректности исправлений в legacy_module."""

import hashlib
import json
from pathlib import Path

import pytest

from src.legacy_module import (
    authenticate,
    calculate_discount,
    compute_hash,
    get_user_input,
    list_files,
    long_function,
    parse_config,
    pick_random,
    process,
)


def test_calculate_discount_basic() -> None:
    assert calculate_discount(100, 10) == pytest.approx(90.0)


def test_calculate_discount_none_price() -> None:
    assert calculate_discount(None) == 0.0


def test_calculate_discount_invalid_raises() -> None:
    with pytest.raises(ValueError, match="bad discount"):
        calculate_discount(100, 150)


def test_calculate_discount_no_shared_mutable_default() -> None:
    history: list[float] = []
    calculate_discount(50, 0, history)
    calculate_discount(100, 10)
    assert history == [50]


def test_parse_config_valid_and_missing(tmp_path: Path) -> None:
    cfg = tmp_path / "config.json"
    cfg.write_text(json.dumps({"debug": True}), encoding="utf-8")
    assert parse_config(cfg) == {"debug": True}
    assert parse_config(tmp_path / "missing.json") == {}


def test_authenticate_env_var(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ADMIN_PASSWORD", "test-secret")
    assert authenticate("admin", "test-secret") is True
    assert authenticate("admin", "wrong") is False
    assert authenticate("", "test-secret") is False


def test_get_user_input_safe_literal(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("builtins.input", lambda _: "[1, 2, 3]")
    assert get_user_input("> ") == [1, 2, 3]


def test_compute_hash_str() -> None:
    expected = hashlib.sha256(b"abc").hexdigest()
    assert compute_hash("abc") == expected
    assert compute_hash(b"abc") == expected


def test_list_files(tmp_path: Path) -> None:
    file_path = tmp_path / "sample.txt"
    file_path.write_text("hello", encoding="utf-8")
    assert list_files(tmp_path) == [str(file_path)]


def test_pick_random() -> None:
    items = ["a", "b", "c"]
    assert pick_random(items) in items


def test_process_empty_and_none() -> None:
    assert process([]) == []
    assert process(None) == []
    assert process([0, 1, "", "ok", None]) == [1, "ok"]


def test_long_function(capsys: pytest.CaptureFixture[str]) -> None:
    assert long_function(1, 2, 3, 4, 5) == 15
    captured = capsys.readouterr()
    assert "The total is 15" in captured.out
