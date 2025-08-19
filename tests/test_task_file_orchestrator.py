import json

from src.tasks_file_orchestrator import TaskFileOrchestrator


def test_load_missing_file_returns_empty(tmp_path):
    path = tmp_path / "tasks.json"
    orch = TaskFileOrchestrator(str(path))

    assert orch.load_tasks_from_json() == []


def test_load_broken_json_returns_empty(tmp_path):
    path = tmp_path / "tasks.json"
    path.write_text("{ not-a-json", encoding="utf-8")
    orch = TaskFileOrchestrator(str(path))

    assert orch.load_tasks_from_json() == []


def test_save_and_load_roundtrip(tmp_path):
    path = tmp_path / "tasks.json"
    orch = TaskFileOrchestrator(str(path))

    sample = [
        {
            "id": "1",
            "content": "Task A",
            "description": "",
            "priority": 2,
            "due_date": "2025-08-19",
            "completed_at": None,
        },
        {
            "id": "2",
            "content": "Task B",
            "description": "desc",
            "priority": 3,
            "due_date": None,
            "completed_at": None,
        },
    ]
    orch.save_tasks_to_json(sample)

    assert path.exists()
    loaded = orch.load_tasks_from_json()
    assert loaded == sample


def test_normalize_task_parses_dates_and_priority():
    orch = TaskFileOrchestrator(":memory:")

    raw = {
        "id": 123,  # будет строкой
        "content": "  Buy milk  ",
        "description": "  desc ",
        "priority": "4",
        "due_date": "2025-08-19",  # 'YYYY-MM-DD' -> останется 'YYYY-MM-DD'
        "completed_at": "2025-08-19T08:00:00Z",  # ISO со знаком 'Z' -> строка сохранится
    }
    norm = orch.normalize_task(raw)

    assert norm["id"] == "123"
    assert norm["content"] == "Buy milk"
    assert norm["description"] == "desc"
    assert norm["priority"] == 4
    assert norm["due_date"] == "2025-08-19"
    # нормализация не парсит ISO целиком — просто возвращает строку
    assert norm["completed_at"] == "2025-08-19T08:00:00Z"


def test_normalize_task_handles_empty_and_invalid_dates():
    orch = TaskFileOrchestrator(":memory:")

    raw = {
        "id": None,  # превратится в "None" согласно текущей реализации
        "content": "",
        "description": "",
        "priority": 1,
        "due_date": "",  # -> None
        "completed_at": "not-a-date",  # -> None
    }
    norm = orch.normalize_task(raw)

    assert norm["id"] == "None"
    assert norm["due_date"] is None
    assert norm["completed_at"] is None
    assert norm["priority"] == 1


def test_normalize_task_priority_out_of_range_sets_1():
    orch = TaskFileOrchestrator(":memory:")

    raw = {"priority": 99}
    norm = orch.normalize_task(raw)
    assert norm["priority"] == 1

    raw = {"priority": 0}
    norm = orch.normalize_task(raw)
    assert norm["priority"] == 1


def test_add_task_creates_file_and_appends(tmp_path):
    path = tmp_path / "tasks.json"
    orch = TaskFileOrchestrator(str(path))

    # файла ещё нет
    assert not path.exists()

    task1 = {
        "id": "a1",
        "content": "First",
        "description": "",
        "priority": 2,
        "due_date": "2025-08-19",
        "completed_at": None,
    }
    orch.add_task_to_file(task1)

    assert path.exists()
    data = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["id"] == "a1"
    assert data[0]["priority"] == 2

    # добавим ещё одну
    orch.add_task_to_file(
        {
            "id": "a2",
            "content": "Second",
            "description": "d",
            "priority": 3,
            "due_date": None,
            "completed_at": None,
        }
    )

    data = json.loads(path.read_text(encoding="utf-8"))
    assert len(data) == 2
    assert {t["id"] for t in data} == {"a1", "a2"}


def test_save_tasks_to_json_overwrites(tmp_path):
    path = tmp_path / "tasks.json"
    orch = TaskFileOrchestrator(str(path))

    orch.save_tasks_to_json([{"id": "1"}])
    assert json.loads(path.read_text(encoding="utf-8")) == [{"id": "1"}]

    # перезаписываем новым содержимым
    orch.save_tasks_to_json([{"id": "2"}])
    assert json.loads(path.read_text(encoding="utf-8")) == [{"id": "2"}]


def test_load_tasks_returns_empty_when_root_is_not_list(tmp_path):
    path = tmp_path / "tasks.json"
    path.write_text('{"id": "not-a-list"}', encoding="utf-8")
    orch = TaskFileOrchestrator(str(path))

    assert orch.load_tasks_from_json() == []
