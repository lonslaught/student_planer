"""
Юнит-тесты для функций из src.utils:
- format_date
- show_tasks
- filter_tasks (интерактивная: мокаем input и время)
- parse_date_or_none
- parse_priority
- create_new_task (интерактивная: мокаем input)
"""

import builtins
from datetime import datetime, timezone

import pytest

from src import utils


class FixedDateTime(datetime):
    """
    Класс-замена для utils.datetime, чтобы зафиксировать "сегодня".
    Возвращает 2025-08-19 в UTC.
    """

    @classmethod
    def now(cls, tz=None):
        tz = tz or timezone.utc
        return cls(2025, 8, 19, 12, 0, 0, tzinfo=tz)


def iter_inputs(monkeypatch, answers):
    """
    Подменяет builtins.input на итератор по answers.
    """
    it = iter(answers)

    def _fake_input(prompt=""):
        return next(it)

    monkeypatch.setattr(builtins, "input", _fake_input)


def test_format_date_valid():
    assert utils.format_date("2025-08-19") == "19.08.2025"


def test_format_date_none_returns_placeholder():
    assert utils.format_date(None) == "Отсутствует"


def test_format_date_invalid_raises_value_error():
    with pytest.raises(ValueError):
        utils.format_date("19-08-2025")  # неверный формат


def test_parse_date_or_none_valid():
    assert utils.parse_date_or_none("2025-08-19") == "2025-08-19"


def test_parse_date_or_none_empty_returns_none(capsys):
    assert utils.parse_date_or_none("") is None
    captured = capsys.readouterr()
    assert captured.out == ""


def test_parse_date_or_none_invalid_prints_and_returns_none(capsys):
    assert utils.parse_date_or_none("invalid-date") is None
    captured = capsys.readouterr()
    assert "Некорректная дата" in captured.out


def test_parse_priority_valid_values():
    assert utils.parse_priority("1") == 1
    assert utils.parse_priority("4") == 4


def test_parse_priority_out_of_range_returns_1(capsys):
    assert utils.parse_priority("0") == 1
    assert utils.parse_priority("5") == 1
    out = capsys.readouterr().out
    assert "Приоритет должен быть числом от 1 до 4" in out


def test_parse_priority_invalid_string_returns_1(capsys):
    assert utils.parse_priority("abc") == 1
    out = capsys.readouterr().out
    assert "Некорректный ввод приоритета" in out


def test_show_tasks_prints_expected_lines(capsys):
    tasks = [
        {
            "id": "t1",
            "due_date": "2025-08-19",
            "completed_at": None,
            "content": "Task A",
            "description": "Desc A",
            "priority": 2,
        }
    ]
    utils.show_tasks(tasks)
    out = capsys.readouterr().out

    assert "ID: t1" in out
    assert "Назначенная дата выполнения: 19.08.2025" in out
    assert "Дата выполнения: Отсутствует" in out
    assert "Задача: Task A" in out
    assert "Описание задачи: Desc A" in out
    assert "Приоритет: 2" in out


def test_filter_tasks_by_priority_keyword_and_due_today(monkeypatch):
    # Фиксируем "сегодня" = 2025-08-19 UTC
    monkeypatch.setattr(utils, "datetime", FixedDateTime)

    tasks = [
        {
            "id": "ok",
            "due_date": "2025-08-19",  # сегодня
            "completed_at": None,
            "content": "Important ABC",
            "description": "foo",
            "priority": 2,
        },
        {
            "id": "wrong-priority",
            "due_date": "2025-08-19",
            "completed_at": None,
            "content": "Important ABC",
            "description": "",
            "priority": 4,
        },
        {
            "id": "no-keyword",
            "due_date": "2025-08-19",
            "completed_at": None,
            "content": "Something else",
            "description": "",
            "priority": 2,
        },
        {
            "id": "yesterday",
            "due_date": "2025-08-18",
            "completed_at": None,
            "content": "Important ABC",
            "description": "",
            "priority": 2,
        },
        {
            "id": "no-due",
            "due_date": None,
            "completed_at": None,
            "content": "Important ABC",
            "description": "",
            "priority": 2,
        },
    ]

    iter_inputs(monkeypatch, ["2", "abc", "да"])

    filtered = utils.filter_tasks(tasks)
    assert isinstance(filtered, list)
    assert [t["id"] for t in filtered] == ["ok"]


def test_filter_tasks_invalid_priority_empty_keyword_no_due_filter(monkeypatch, capsys):
    tasks = [
        {
            "id": "t1",
            "due_date": "2025-08-19",
            "completed_at": None,
            "content": "hello",
            "description": "",
            "priority": 2,
        },
        {
            "id": "t2",
            "due_date": None,
            "completed_at": None,
            "content": "world",
            "description": "",
            "priority": 3,
        },
    ]

    iter_inputs(monkeypatch, ["abc", "", "нет"])

    result = utils.filter_tasks(tasks)
    assert result == tasks  # никаких фильтров не применилось
    out = capsys.readouterr().out
    assert "Приоритет должен быть числом от 1 до 4" in out


def test_create_new_task(monkeypatch):
    iter_inputs(monkeypatch, ["2025-08-19", "", "Task X", "Desc X", "5"])

    new_task = utils.create_new_task()
    assert isinstance(new_task, dict)
    assert new_task["due_date"] == "2025-08-19"
    assert new_task["completed_at"] is None
    assert new_task["content"] == "Task X"
    assert new_task["description"] == "Desc X"
    assert new_task["priority"] == 1
    assert new_task["id"] is None


def test_filter_tasks_priority_out_of_range(monkeypatch, capsys):
    tasks = [
        {
            "id": "t1",
            "due_date": "2025-08-19",
            "completed_at": None,
            "content": "hello",
            "description": "",
            "priority": 2,
        },
        {
            "id": "t2",
            "due_date": None,
            "completed_at": None,
            "content": "world",
            "description": "",
            "priority": 3,
        },
    ]

    iter_inputs(monkeypatch, ["10", "", "нет"])

    result = utils.filter_tasks(tasks)

    assert result == tasks

    out = capsys.readouterr().out
    assert "Приоритет должен быть числом от 1 до 4" in out
