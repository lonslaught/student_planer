"""
Юнит-тесты для TodoistOrchestrator без реального обращения к сети.
Используются стабы/моки ответов и фейковая Session.
"""

import pytest
import requests

from src.todoist_orchestrator import TodoistError, TodoistOrchestrator


class StubResponse:
    """Мини-замена requests.Response с предсказуемым поведением .json()."""

    def __init__(
        self,
        status_code=200,
        json_data=None,
        text="",
        headers=None,
        url="https://api.todoist.com/api/v1/tasks",
    ):
        self.status_code = status_code
        self._json_data = json_data
        self.text = text
        self.headers = headers or {}
        self.url = url

    def json(self):
        if self._json_data is None:
            # Имитация поведения requests: .json() кидает JSONDecodeError при не-JSON теле
            raise requests.JSONDecodeError("Expecting value", doc=self.text, pos=0)
        return self._json_data


class FakeSession(requests.Session):
    """
    Подделка requests.Session:
    - возвращает заранее заданный StubResponse;
    - либо выбрасывает указанное исключение (например, RequestException).
    """

    def __init__(
        self, response: StubResponse | None = None, error: Exception | None = None
    ):
        super().__init__()
        self._response = response
        self._error = error
        self.captured = {"method": None, "url": None, "kwargs": None}

    def request(self, method, url, **kwargs):
        self.captured["method"] = method
        self.captured["url"] = url
        self.captured["kwargs"] = kwargs
        if self._error is not None:
            raise self._error
        return self._response or StubResponse()


def test_session_headers_set_on_init():
    cli = TodoistOrchestrator(api_token="TEST_TOKEN")
    assert cli.session.headers.get("Authorization") == "Bearer TEST_TOKEN"
    assert cli.session.headers.get("Accept") == "application/json"
    assert cli.session.headers.get("Content-Type") == "application/json"


def test_request_success_returns_response():
    ok = StubResponse(status_code=200, json_data={"ok": True})
    cli = TodoistOrchestrator(api_token="X")
    cli.session = FakeSession(response=ok)

    resp = cli._request("GET", "/api/v1/tasks")
    assert resp is ok
    assert cli.session.captured["method"] == "GET"
    assert cli.session.captured["url"] == f"{cli.BASE_URL}/api/v1/tasks"
    assert cli.session.captured["kwargs"]["timeout"] == cli.timeout


def test_request_network_error_raises_todoist_error():
    cli = TodoistOrchestrator(api_token="X")
    cli.session = FakeSession(error=requests.RequestException("boom"))

    with pytest.raises(TodoistError) as ei:
        cli._request("GET", "/api/v1/tasks")

    err = ei.value
    assert err.status_code == -1
    assert err.description == "RequestError"


def test_request_non_2xx_with_json_error_message():
    body = {"error": "Invalid token"}
    cli = TodoistOrchestrator(api_token="bad")
    cli.session = FakeSession(response=StubResponse(status_code=401, json_data=body))

    with pytest.raises(TodoistError) as ei:
        cli._request("GET", "/api/v1/tasks")

    assert ei.value.status_code == 401
    assert "Invalid token" in str(ei.value)


def test_request_non_2xx_with_text_body():
    cli = TodoistOrchestrator(api_token="X")
    # json_data=None => .json() кинет JSONDecodeError, код должен взять response.text
    cli.session = FakeSession(
        response=StubResponse(
            status_code=500, json_data=None, text="Internal Server Error"
        )
    )

    with pytest.raises(TodoistError) as ei:
        cli._request("GET", "/api/v1/tasks")

    assert ei.value.status_code == 500
    assert "Internal Server Error" in str(ei.value)


def test_format_task_with_due():
    raw = {
        "id": "123",
        "due": {"date": "2025-08-19"},
        "completed_at": None,
        "content": "Task",
        "description": "Desc",
        "priority": 2,
    }
    out = TodoistOrchestrator.format_task(raw)
    assert out == {
        "id": "123",
        "due_date": "2025-08-19",
        "completed_at": None,
        "content": "Task",
        "description": "Desc",
        "priority": 2,
    }


def test_format_task_without_due():
    raw = {
        "id": "123",
        "due": None,
        "completed_at": "2025-08-19T08:00:00Z",
        "content": "Task",
        "description": "",
        "priority": 1,
    }
    out = TodoistOrchestrator.format_task(raw)
    assert out["due_date"] is None
    assert out["completed_at"] == "2025-08-19T08:00:00Z"
    assert out["content"] == "Task"
    assert out["priority"] == 1


def test_get_tasks_happy_path_maps_results():
    payload = {
        "results": [
            {
                "id": "1",
                "due": {"date": "2025-08-19"},
                "completed_at": None,
                "content": "A",
                "description": "",
                "priority": 2,
            },
            {
                "id": "2",
                "due": None,
                "completed_at": None,
                "content": "B",
                "description": "d",
                "priority": 3,
            },
        ]
    }
    cli = TodoistOrchestrator(api_token="X")
    cli.session = FakeSession(response=StubResponse(status_code=200, json_data=payload))

    tasks = cli.get_tasks()
    assert isinstance(tasks, list)
    assert len(tasks) == 2
    assert tasks[0]["id"] == "1"
    assert tasks[0]["due_date"] == "2025-08-19"
    assert tasks[0]["priority"] == 2
    assert cli.session.captured["url"].endswith("/api/v1/tasks")


def test_get_tasks_propagates_http_error():
    cli = TodoistOrchestrator(api_token="X")
    cli.session = FakeSession(
        response=StubResponse(status_code=403, json_data={"message": "Forbidden"})
    )

    with pytest.raises(TodoistError) as ei:
        cli.get_tasks()

    assert ei.value.status_code == 403
